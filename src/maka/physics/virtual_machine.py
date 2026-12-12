"""Virtual-machine path-tracking surrogate (Section 3.5 / 4.2).

"Run MyVirtual Machine provides a simulated path-tracking error field that is projected
onto the same inspection keys k through a deterministic mapping operator that aligns
simulation outputs and inspection locations in the CAD frame.  Let v_k denote the
simulated combined deviation at pair k ... and define the per-surface pathing deviation
as p_k = v_k/2."

Section 4.2: "Path-tracking deviation is estimated using Siemens Run MyVirtual Machine by
comparing the predicted executed tool motion to the nominal G-code trajectory.  These
virtual machining results capture systematic path-tracking errors that arise from machine
kinematics and controller behavior."

Model (per surface, inches):

    e_lag   = v_feed / omega_v                       tangential following lag
    e_con   = gamma * kappa_k * e_lag^2              curvature-induced normal contour error
    e_kin   = e_rot * cos(tilt) + e_xform * shape_k  4-axis kinematic transformation bias
    v_k     = 2 * (e_con + e_kin)                    combined thickness-direction deviation
    p_k     = v_k / 2

``gamma``, ``omega_v``, ``e_rot`` and the transformation bias are not reported in the
paper; they are set so that ``p_k`` lands in the 1e-3 in band implied by the compensation
values printed in Table 4, and the *shape* of ``v_k`` follows the curvature of the nominal
path.  The tangential lag ``e_lag`` deliberately does not enter the normal deviation: it
displaces the tool along the path, not across it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .cutting import DEFAULT_CUTTER, ParameterSet
from .geometry import PAIRS, InspectionPair

# Trak VMC10si axis dynamics (ASSUMPTION: the paper does not report drive gains).
SERVO_POLE_RAD_S = 55.0
CONTOUR_GAIN = 42.0
ROTARY_POSITION_ERROR_IN = 2.2e-4
TRANSFORM_BIAS_IN = 6.0e-4
TILT_DEG = 25.0


@dataclass
class NominalPath:
    """Discretised nominal G-code trajectory in the CAD frame."""

    u: np.ndarray
    span: np.ndarray
    curvature: np.ndarray  # 1/in

    @property
    def curvature_max(self) -> float:
        return float(self.curvature.max())


def build_nominal_path(n_samples: int = 512) -> NominalPath:
    u = np.linspace(0.0, 1.0, n_samples)
    # root -> tip sweep with a leading-edge nose radius, so curvature peaks near the
    # tip/leading edge exactly where the blade is also most compliant
    curvature = 6.2 * np.exp(-(((u - 0.74) / 0.20) ** 2)) + 1.1
    return NominalPath(u=u, span=u, curvature=curvature)


PATH = build_nominal_path()


def following_error(params: ParameterSet) -> float:
    """Tangential servo lag, inches (diagnostic only; it is not a normal deviation)."""
    v_in_per_s = params.feed_rate_ipm / 60.0
    return v_in_per_s / SERVO_POLE_RAD_S


def contour_field(params: ParameterSet, pairs: tuple[InspectionPair, ...]) -> np.ndarray:
    e_lag = following_error(params)
    span = np.array([p.span for p in pairs])
    kappa = np.interp(span, PATH.span, PATH.curvature)
    return CONTOUR_GAIN * kappa * e_lag**2


def kinematic_field(pairs: tuple[InspectionPair, ...]) -> np.ndarray:
    """Rotary positioning plus transformation bias, resolved along the tool tilt."""
    tilt = math.radians(TILT_DEG)
    rot = ROTARY_POSITION_ERROR_IN * math.cos(tilt)
    shape = np.array([0.35 + 0.65 * p.span for p in pairs])
    return rot + TRANSFORM_BIAS_IN * shape


def pathing_field(params: ParameterSet, pairs: tuple[InspectionPair, ...] = PAIRS) -> np.ndarray:
    """Combined thickness-direction path-tracking deviation ``v_k``, inches."""
    return 2.0 * (contour_field(params, pairs) + kinematic_field(pairs))


def per_surface_pathing(params: ParameterSet, pairs: tuple[InspectionPair, ...] = PAIRS) -> np.ndarray:
    """``p_k = v_k / 2`` (Section 3.5)."""
    return pathing_field(params, pairs) / 2.0


def mapping_operator_report(params: ParameterSet) -> dict[str, float]:
    v = pathing_field(params)
    return {
        "following_error_in": following_error(params),
        "contour_error_max_in": float(contour_field(params, PAIRS).max()),
        "kinematic_error_in": float(kinematic_field(PAIRS)[0]),
        "max_combined_v_k_in": float(v.max()),
        "min_combined_v_k_in": float(v.min()),
        "mean_p_k_in": float((v / 2.0).mean()),
        "cutter_diameter_in": DEFAULT_CUTTER.diameter_in,
        "n_path_samples": int(PATH.u.size),
    }
