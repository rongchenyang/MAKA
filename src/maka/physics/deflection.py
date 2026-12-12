"""Workpiece deflection surrogate (Section 4.2, Figure 7).

Section 4.2: "Workpiece deflection is estimated using ThirdWave simulations that model
how the blade deforms as the tool engages the pressure and suction sides under candidate
process parameters such as spindle speed, feed rate, and surface feet per minute."

A full FEM solver is obviously out of scope for this reproduction, so the module
implements a *physics-structured surrogate*:

    delta(pair, params) = q * F_t(pair, params) * Phi(pair)

  F_t = K_s * a_axial * f_t   tangential cutting force (orthogonal cutting mechanics,
                              K_s the specific cutting force of Ti-6Al-4V)
  Phi = ((0.25 + 0.75*lambda)^3) / ((1 - 0.65*lambda)^3 * (1 - 0.55*lambda))
                              local flexibility of a tapered, thinning cantilever:
                              grows toward the tip because the effective lever arm cubed
                              wins over the wall thickness cubed
  q   single dimensional calibration constant, fitted to the twelve displacement values
      printed in Figure 7 (Section 5.4.3 of the reproduction report)

The surrogate therefore preserves the two behaviours the paper relies on: deflection is
proportional to cutting force (so it drops when feed per tooth drops) and it concentrates
at the blade tip and leading edge.  Absolute magnitudes are calibrated, not predicted.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .cutting import DEFAULT_CUTTER, ParameterSet
from .geometry import InspectionPair, PAIRS

# Ti-6Al-4V specific cutting force, ~300 MPa (43.5e3 psi).
K_S_PSI = 43_500.0
E_TI_PSI = 16.5e6
BLADE_LENGTH_IN = 3.0          # Section 4.1: "a rotor blade with a length of 3 in"
WALL_ROOT_IN = 0.10
CHORD_ROOT_IN = 1.00


@dataclass(frozen=True)
class BladeSection:
    span: float
    wall_in: float
    chord_in: float
    lever_in: float

    @property
    def second_moment_in4(self) -> float:
        return self.chord_in * self.wall_in**3 / 12.0

    @property
    def cantilever_compliance(self) -> float:
        return self.lever_in**3 / (3.0 * E_TI_PSI * self.second_moment_in4)


def section(pair: InspectionPair) -> BladeSection:
    lam = pair.span
    return BladeSection(
        span=lam,
        wall_in=WALL_ROOT_IN * (1.0 - 0.65 * lam),
        chord_in=CHORD_ROOT_IN * (1.0 - 0.55 * lam),
        lever_in=BLADE_LENGTH_IN * (0.25 + 0.75 * lam),
    )


def local_flexibility(pair: InspectionPair) -> float:
    """Un-normalised Phi of the surrogate."""
    lam = pair.span
    lever = (0.25 + 0.75 * lam) ** 3
    thin = (1.0 - 0.65 * lam) ** 3
    narrow = (1.0 - 0.55 * lam)
    base = lever / (thin * narrow)
    # leading-edge pairs are stiffer in chord but see a less supported local bay
    edge = 1.0 + 0.35 * (1.0 - pair.pitch_axis)
    return base * edge


def cutting_force(pair: InspectionPair, params: ParameterSet) -> float:
    """Tangential force at the pair, lbf."""
    return K_S_PSI * params.axial_engagement_in * params.feed_per_tooth_in


class DeflectionSurrogate:
    """Calibrated deflection field: displacement magnitude per inspection pair."""

    def __init__(self, scale_q: float = 1.0, engagement_scale: float = 1.0):
        self.scale_q = scale_q
        self.engagement_scale = engagement_scale

    def with_engagement(self, scale: float) -> "DeflectionSurrogate":
        return DeflectionSurrogate(self.scale_q, scale)

    def displacement(self, pair: InspectionPair, params: ParameterSet) -> float:
        eng = params.axial_engagement_in * self.engagement_scale
        force = K_S_PSI * eng * params.feed_per_tooth_in
        return self.scale_q * force * local_flexibility(pair)

    def field(self, pairs: tuple[InspectionPair, ...], params: ParameterSet) -> np.ndarray:
        return np.array([self.displacement(p, params) for p in pairs])

    def sensitivity(self, params: ParameterSet) -> dict[str, float]:
        """Screening signal used by MAKA: how compliance responds to speed and feed."""
        base = self.field(PAIRS, params)
        feed_up = ParameterSet(
            sfm=params.sfm,
            feed_per_tooth_in=params.feed_per_tooth_in * 1.25,
            spindle_rpm=params.spindle_rpm,
            feed_rate_ipm=params.feed_rate_ipm * 1.25,
            axial_engagement_in=params.axial_engagement_in,
            radial_engagement_in=params.radial_engagement_in,
        )
        speed_up = ParameterSet(
            sfm=params.sfm * 1.25,
            feed_per_tooth_in=params.feed_per_tooth_in / 1.25,
            spindle_rpm=int(params.spindle_rpm * 1.25),
            feed_rate_ipm=params.feed_rate_ipm,
            axial_engagement_in=params.axial_engagement_in,
            radial_engagement_in=params.radial_engagement_in,
        )
        return {
            "mean_in": float(base.mean()),
            "max_in": float(base.max()),
            "d_mean_per_25pct_feed": float(self.field(PAIRS, feed_up).mean() - base.mean()),
            "d_mean_per_25pct_speed": float(self.field(PAIRS, speed_up).mean() - base.mean()),
            "hotspot_pair": PAIRS[int(np.argmax(base))].key,
        }


def fit_to_reference(
    reference: dict[str, dict[str, float]],
    pairs_by_key: dict[str, InspectionPair],
    sets_by_row: dict[str, ParameterSet],
) -> tuple[DeflectionSurrogate, dict[str, float], float]:
    """Least-squares fit of ``q`` and one engagement scale per parameter row.

    ``reference`` maps row label -> {pair_key: displacement_in}.
    Returns (surrogate, per-row engagement scales, R^2).
    """
    from scipy.optimize import least_squares

    rows = list(reference)
    phi = {
        row: np.array([local_flexibility(pairs_by_key[k]) for k in reference[row]])
        for row in rows
    }
    f_t = {row: sets_by_row[row].feed_per_tooth_in for row in rows}
    target = {row: np.array([reference[row][k] for k in reference[row]]) for row in rows}

    def residual(x: np.ndarray) -> np.ndarray:
        q = x[0]
        out = []
        for i, row in enumerate(rows):
            eng = x[i + 1]
            pred = q * (K_S_PSI * sets_by_row[row].axial_engagement_in * eng) * f_t[row] * phi[row]
            out.append(np.log10(np.maximum(pred, 1e-12)) - np.log10(target[row]))
        return np.concatenate(out)

    x0 = np.array([1e-9] + [1.0] * len(rows))
    sol = least_squares(residual, x0, bounds=([1e-14] + [1e-3] * len(rows), [1e-2] + [50.0] * len(rows)))
    q = float(sol.x[0])
    scales = {row: float(sol.x[i + 1]) for i, row in enumerate(rows)}

    all_pred, all_obs = [], []
    for row in rows:
        sur = DeflectionSurrogate(q, scales[row])
        all_pred.append([sur.displacement(pairs_by_key[k], sets_by_row[row]) for k in reference[row]])
        all_obs.append(list(reference[row].values()))
    p = np.concatenate([np.array(v) for v in all_pred])
    o = np.concatenate([np.array(v) for v in all_obs])
    ss_res = float(np.sum((p - o) ** 2))
    ss_tot = float(np.sum((o - o.mean()) ** 2))
    return DeflectionSurrogate(q, 1.0), scales, 1.0 - ss_res / ss_tot


def hotspot_pairs(sur: DeflectionSurrogate, params: ParameterSet, top: int = 3) -> list[str]:
    order = np.argsort([-sur.displacement(p, params) for p in PAIRS])
    return [PAIRS[i].key for i in order[:top]]


def engagement_for_row(scale: float, params: ParameterSet) -> float:
    return params.axial_engagement_in * scale


def rpm_for_sfm(sfm: float) -> int:
    return int(round(sfm * 12.0 / (math.pi * DEFAULT_CUTTER.diameter_in)))
