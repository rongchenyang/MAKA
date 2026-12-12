"""Compensation geometry tools (Section 3.5, Table 2, category "Compensation geometry").

"Map a selected signed correction Delta_k to axial and radial offsets under the
fixed-tilt model and return t_k = [t_{r,k}, t_{l,k}]^T."

Section 3.5 states

    t_{r,k} = Delta_k cos(theta),   t_{l,k} = Delta_k sin(theta),   theta = 25 deg

The fifteen rows printed in Table 4 of the same paper all satisfy
``Tlc / Trc = cot(25 deg) = 2.1445``, i.e. the *printed table* uses the swapped
assignment ``Trc = Delta sin(theta)``, ``Tlc = Delta cos(theta)``.  Both conventions are
implemented and selectable so the discrepancy is explicit rather than silently resolved.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

from ..constants import TOOL_TILT_DEG
from ..physics.virtual_machine import pathing_field
from ..provenance import make_output_ref
from .decomposition import decompose
from .inspection import resolve_pair_keys, resolve_parts
from .registry import ToolContext, ToolRegistry, ToolResult

CONVENTION_PAPER_TEXT = "paper_text"       # t_r = D cos, t_l = D sin
CONVENTION_TABLE_4 = "table_4"             # t_r = D sin, t_l = D cos


def tilt_components(delta: np.ndarray, theta_deg: float = TOOL_TILT_DEG,
                    convention: str = CONVENTION_PAPER_TEXT) -> tuple[np.ndarray, np.ndarray]:
    theta = math.radians(theta_deg)
    if convention == CONVENTION_PAPER_TEXT:
        return delta * math.cos(theta), delta * math.sin(theta)   # radial, axial
    if convention == CONVENTION_TABLE_4:
        return delta * math.sin(theta), delta * math.cos(theta)
    raise ValueError(f"unknown tilt convention '{convention}'")


def _components(ctx: ToolContext, args: dict[str, Any]):
    data = ctx.dataset
    keys = resolve_pair_keys(args, data.pair_keys)
    parts = resolve_parts(args, data.parts)
    ki = [data.index_of(k) for k in keys]
    pi = [data.part_index(p) for p in parts]
    s = data.s[np.ix_(ki, pi)]
    p = (np.asarray(args["p_pathing_in"], dtype=float) if args.get("p_pathing_in")
         else pathing_field(data.params)[ki] / 2.0)
    d = decompose(s, p)
    n_star = int(args.get("target_part", max(parts)))
    return keys, parts, s, p, d, n_star


def signed_correction(d: dict[str, Any], p: np.ndarray, s: np.ndarray, n_star: int,
                      parts: list[int], source: str,
                      upstream: np.ndarray | None = None) -> np.ndarray:
    """Delta_k: signed equivalent correction along the tool axis at pair k.

    For ``drift`` and ``residual_systematic`` the value *must* come from the AA step that
    produced it (Section 3.2: "the output of one feeds the next"); the tool refuses to
    silently recompute a number the answer is supposed to cite.
    """
    n_idx = parts.index(n_star)
    if source == "drift":
        if upstream is None:
            raise ValueError("source='drift' needs w_drift_in from rb_compute_wear_drift")
        return -np.asarray(upstream, dtype=float)
    if source == "residual_systematic":
        if upstream is None:
            raise ValueError("source='residual_systematic' needs residual_systematic_signed_in "
                             "from rb_compute_residual_systematic")
        return -np.asarray(upstream, dtype=float)
    if source == "baseline_systematic":
        return -d["c_baseline"]
    if source == "uncompensated_total":
        # everything a tool offset can act on once the toolpath has absorbed p_k
        return -(s[:, n_idx] - p)
    if source == "predicted_total":
        return -s[:, n_idx]
    raise ValueError(f"unknown correction source '{source}'")


def register(reg: ToolRegistry) -> None:
    def _delta(args, ctx, state):
        keys, parts, s, p, d, n_star = _components(ctx, args)
        source = args.get("source", "uncompensated_total")
        upstream = args.get("w_drift_in") if source == "drift" else (
            args.get("residual_systematic_signed_in") if source == "residual_systematic" else None
        )
        delta = signed_correction(d, p, s, n_star, parts, source, upstream)
        if len(delta) != len(keys):
            raise ValueError(f"upstream correction vector has {len(delta)} entries for "
                             f"{len(keys)} pair keys")
        return keys, parts, s, p, d, n_star, source, delta

    def rb_compute_radius_offset(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        keys, parts, s, p, d, n_star, source, delta = _delta(args, ctx, state)
        radial, axial = tilt_components(delta, float(args.get("tilt_deg", TOOL_TILT_DEG)),
                                        args.get("tilt_convention", CONVENTION_PAPER_TEXT))
        return ToolResult(
            output_ref=make_output_ref("rb_compute_radius_offset", dict(args), state.turn),
            tool="rb_compute_radius_offset", step=state.turn,
            values={"pair_keys": keys, "delta_in": list(map(float, delta)),
                    "t_radial_in": list(map(float, radial)), "source": source,
                    "target_part": n_star,
                    "tilt_convention": args.get("tilt_convention", CONVENTION_PAPER_TEXT)},
            table=pd.DataFrame({"pair_key": keys, "Delta_in": delta, "t_r_in": radial}),
        )

    def rb_compute_tool_length(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        keys, parts, s, p, d, n_star, source, delta = _delta(args, ctx, state)
        radial, axial = tilt_components(delta, float(args.get("tilt_deg", TOOL_TILT_DEG)),
                                        args.get("tilt_convention", CONVENTION_PAPER_TEXT))
        return ToolResult(
            output_ref=make_output_ref("rb_compute_tool_length", dict(args), state.turn),
            tool="rb_compute_tool_length", step=state.turn,
            values={"pair_keys": keys, "delta_in": list(map(float, delta)),
                    "t_length_in": list(map(float, axial)), "source": source,
                    "target_part": n_star,
                    "tilt_convention": args.get("tilt_convention", CONVENTION_PAPER_TEXT)},
            table=pd.DataFrame({"pair_key": keys, "Delta_in": delta, "t_l_in": axial}),
        )

    def rb_compute_pair_tool_comp(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        keys, parts, s, p, d, n_star, source, delta = _delta(args, ctx, state)
        theta = float(args.get("tilt_deg", TOOL_TILT_DEG))
        conv = args.get("tilt_convention", CONVENTION_PAPER_TEXT)
        radial, axial = tilt_components(delta, theta, conv)

        max_r = float(args.get("max_radius_offset_in", 0.0050))
        max_l = float(args.get("max_length_offset_in", 0.0100))
        clipped_r = np.clip(radial, -max_r, max_r)
        clipped_l = np.clip(axial, -max_l, max_l)
        bounded = (np.abs(radial) > max_r) | (np.abs(axial) > max_l)

        df = pd.DataFrame({
            "Pair Key": keys,
            "Trc": np.round(np.abs(clipped_r), 6),
            "Tlc": np.round(np.abs(clipped_l), 6),
            "Delta_in": np.round(delta, 6),
            "bounded": bounded,
        })
        return ToolResult(
            output_ref=make_output_ref("rb_compute_pair_tool_comp", dict(args), state.turn),
            tool="rb_compute_pair_tool_comp", step=state.turn,
            values={
                "pair_keys": keys,
                "t_vectors": [list(map(float, [r, l])) for r, l in zip(clipped_r, clipped_l)],
                "Trc_in": list(map(float, np.abs(clipped_r))),
                "Tlc_in": list(map(float, np.abs(clipped_l))),
                "delta_in": list(map(float, delta)),
                "theta_deg": theta,
                "tilt_convention": conv,
                "bounded_keys": [k for k, b in zip(keys, bounded) if b],
                "target_part": n_star,
                "source": source,
                "definition": "t_k = [t_{r,k}, t_{l,k}]^T under the fixed-tilt model",
            },
            table=df,
        )

    common = {
        "pair_keys": None, "pair_start": None, "pair_end": None,
        "parts": None, "part_start": None, "part_end": None,
        "p_pathing_in": None, "target_part": None, "source": "uncompensated_total",
        "w_drift_in": None, "residual_systematic_signed_in": None,
        "tilt_deg": TOOL_TILT_DEG, "tilt_convention": CONVENTION_PAPER_TEXT,
        "max_radius_offset_in": 0.0050, "max_length_offset_in": 0.0100,
    }
    reg.tool(rb_compute_radius_offset, "rb_compute_radius_offset", "compensation_geometry",
             "Radial component t_{r,k} of the fixed-tilt compensation.", optional_args=dict(common))
    reg.tool(rb_compute_tool_length, "rb_compute_tool_length", "compensation_geometry",
             "Axial component t_{l,k} of the fixed-tilt compensation.", optional_args=dict(common))
    reg.tool(rb_compute_pair_tool_comp, "rb_compute_pair_tool_comp", "compensation_geometry",
             "Full compensation vector t_k = [t_{r,k}, t_{l,k}]^T per pair key.",
             optional_args=dict(common))
