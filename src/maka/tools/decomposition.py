"""Deviation decomposition tools (Section 3.5, Table 2).

The three-signal decomposition is the analytical heart of the paper:

    v_{k,n} = delta^p_{k,n} + delta^s_{k,n}          combined thickness-direction deviation
    s_{k,n} = v_{k,n} / 2                            per-surface deviation
    p_k     = v_k / 2                                per-surface pathing deviation (RMVM)
    u_{k,n} = s_{k,n} - p_k                          non-pathing deviation
    u_{k,n} = c_k + b_k (n - 1) + eps_{k,n}          affine model over part index
    b_k     = sum_n (n - n~)(u_{k,n} - u_bar_k) / sum_n (n - n~)^2
    n~      = (N + 1) / 2 ,  u_bar_k = (1/N) sum_n u_{k,n}
    w_k^d   = b_k (n~ - 1)                           drift magnitude (wear proxy)
    c_k     = u_bar_k - b_k (n~ - 1)                 baseline systematic term
    eps_{k,n} = u_{k,n} - c_k - b_k (n - 1)
    w_k^eps = sqrt( (1/(N-2)) sum_n eps_{k,n}^2 )    residual dispersion, N >= 3
    s_bar_k = (1/N) sum_n s_{k,n}
    s_hat_k(n*) = p_k + c_k + b_k (n* - 1)           predicted deviation at target part
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ..config import get_config
from ..physics.cutting import FIGURE7_SETS
from ..physics.virtual_machine import pathing_field
from ..provenance import make_output_ref
from .inspection import resolve_pair_keys, resolve_parts
from .registry import ToolContext, ToolRegistry, ToolResult

MIN_PARTS_FOR_DISPERSION = 3


def _select(ctx: ToolContext, args: dict[str, Any]):
    data = ctx.dataset
    keys = resolve_pair_keys(args, data.pair_keys)
    parts = resolve_parts(args, data.parts)
    ki = [data.index_of(k) for k in keys]
    pi = [data.part_index(p) for p in parts]
    s = data.s[np.ix_(ki, pi)]
    truth_p = data.truth.p_pathing[ki] if data.truth is not None else None
    return data, keys, parts, s, truth_p


def _ref(tool: str, args: dict[str, Any], state) -> str:
    return make_output_ref(tool, {k: v for k, v in args.items()}, state.turn)


def decompose(s: np.ndarray, p: np.ndarray) -> dict[str, Any]:
    """Pure-numerator implementation of the Section 3.5 decomposition."""
    K, N = s.shape
    n_axis = np.arange(1, N + 1, dtype=float)[None, :]
    n_tilde = (N + 1) / 2.0

    u = s - p[:, None]
    u_bar = u.mean(axis=1)

    denom = float(np.sum((n_axis - n_tilde) ** 2))
    if denom == 0.0:      # a single part carries no spanwise slope at all
        b = np.full(K, np.nan)
    else:
        b = np.sum((n_axis - n_tilde) * (u - u_bar[:, None]), axis=1) / denom

    w_d = b * (n_tilde - 1.0)
    c = u_bar - b * (n_tilde - 1.0)

    eps = u - c[:, None] - b[:, None] * (n_axis - 1.0)
    if N >= MIN_PARTS_FOR_DISPERSION:
        w_eps = np.sqrt(np.sum(eps**2, axis=1) / (N - 2))
    else:
        w_eps = np.full(K, np.nan)

    return {
        "N": N,
        "n_tilde": n_tilde,
        "s": s,
        "u": u,
        "u_bar": u_bar,
        "b_drift": b,
        "w_drift": w_d,
        "c_baseline": c,
        "eps": eps,
        "w_eps": w_eps,
        "s_bar": s.mean(axis=1),
    }


def register(reg: ToolRegistry) -> None:
    def rb_compute_pathing_dev(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        """Project the RMVM path-tracking field onto the inspection keys and return p_k."""
        data, keys, parts, s, _ = _select(ctx, args)
        params = args.get("parameters") or data.params or FIGURE7_SETS[1]
        v_k = pathing_field(params)[[data.index_of(k) for k in keys]]
        p_k = v_k / 2.0

        return ToolResult(
            output_ref=_ref("rb_compute_pathing_dev", args, state),
            tool="rb_compute_pathing_dev", step=state.turn,
            values={
                "pair_keys": keys,
                "v_pathing_combined_in": list(map(float, v_k)),
                "p_pathing_in": list(map(float, p_k)),
                "definition": "p_k = v_k / 2 (Section 3.5)",
                "sfm": params.sfm,
                "feed_per_tooth_in": params.feed_per_tooth_in,
                "spindle_rpm": params.spindle_rpm,
                "feed_rate_ipm": params.feed_rate_ipm,
            },
            table=pd.DataFrame({"pair_key": keys, "v_k_in": v_k, "p_k_in": p_k}),
        )

    def rb_compute_wear_drift(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        """Least-squares drift slope b_k and drift magnitude w_k^d."""
        data, keys, parts, s, p_true = _select(ctx, args)
        p = np.asarray(args["p_pathing_in"], dtype=float) if args.get("p_pathing_in") else (
            p_true if p_true is not None else pathing_field(data.params)[[data.index_of(k) for k in keys]] / 2.0
        )
        d = decompose(s, p)

        return ToolResult(
            output_ref=_ref("rb_compute_wear_drift", args, state),
            tool="rb_compute_wear_drift", step=state.turn,
            values={
                "pair_keys": keys,
                "b_drift_in_per_part": list(map(float, d["b_drift"])),
                "w_drift_in": list(map(float, d["w_drift"])),
                "u_bar_in": list(map(float, d["u_bar"])),
                "n_tilde": d["n_tilde"],
                "N": d["N"],
                "u_nonpathing": d["u"],
                "definition": "b_k = sum (n-n~)(u-u_bar) / sum (n-n~)^2 ; w_k^d = b_k (n~-1)",
                "interpretation": "drift proxy consistent with systematic evolution across parts; "
                                  "NOT a physical wear state (Section 3.5)",
            },
            table=pd.DataFrame({"pair_key": keys, "b_in_per_part": d["b_drift"],
                                "w_drift_in": d["w_drift"]}),
        )

    def rb_compute_process_variability(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        """Residual dispersion w_k^eps = sqrt( sum eps^2 / (N-2) ), valid for N >= 3."""
        data, keys, parts, s, p_true = _select(ctx, args)
        p = np.asarray(args["p_pathing_in"], dtype=float) if args.get("p_pathing_in") else (
            p_true if p_true is not None else pathing_field(data.params)[[data.index_of(k) for k in keys]] / 2.0
        )
        d = decompose(s, p)
        N = d["N"]
        if N < MIN_PARTS_FOR_DISPERSION:
            return ToolResult(
                output_ref=_ref("rb_compute_process_variability", args, state),
                tool="rb_compute_process_variability", step=state.turn, ok=False,
                error=f"N={N} < {MIN_PARTS_FOR_DISPERSION}: residual dispersion is undefined",
            )
        return ToolResult(
            output_ref=_ref("rb_compute_process_variability", args, state),
            tool="rb_compute_process_variability", step=state.turn,
            values={
                "pair_keys": keys,
                "w_eps_in": list(map(float, d["w_eps"])),
                "eps": d["eps"],
                "N": N,
                "definition": "w_k^eps = sqrt( (1/(N-2)) sum eps_{k,n}^2 ), N >= 3",
            },
            table=pd.DataFrame({"pair_key": keys, "w_eps_in": d["w_eps"]}),
        )

    def rb_compute_residual_systematic(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        """Baseline systematic term c_k and the residual at a target part index n*."""
        data, keys, parts, s, p_true = _select(ctx, args)
        p = np.asarray(args["p_pathing_in"], dtype=float) if args.get("p_pathing_in") else (
            p_true if p_true is not None else pathing_field(data.params)[[data.index_of(k) for k in keys]] / 2.0
        )
        d = decompose(s, p)
        n_star = int(args.get("target_part", max(parts)))
        if n_star not in parts:
            raise ValueError(f"target part {n_star} is not in the selected range {parts}")

        n_idx = parts.index(n_star)
        s_hat = p + d["c_baseline"] + d["b_drift"] * (n_star - 1)
        residual = np.abs(s[:, n_idx] - s_hat)

        return ToolResult(
            output_ref=_ref("rb_compute_residual_systematic", args, state),
            tool="rb_compute_residual_systematic", step=state.turn,
            values={
                "pair_keys": keys,
                "c_baseline_in": list(map(float, d["c_baseline"])),
                "target_part": n_star,
                "s_hat_in": list(map(float, s_hat)),
                "residual_systematic_in": list(map(float, residual)),
                "residual_systematic_signed_in": list(map(float, s[:, n_idx] - s_hat)),
                "s_bar_in": list(map(float, d["s_bar"])),
                "definition": "c_k = u_bar_k - b_k (n~ - 1);  s_hat_k(n*) = p_k + c_k + b_k (n* - 1);"
                              "  residual = |s_{k,n*} - s_hat_k(n*)|",
            },
            table=pd.DataFrame({"pair_key": keys, "c_in": d["c_baseline"],
                                "s_hat_in": s_hat, "residual_in": residual}),
        )

    def rb_compute_attribution_fractions(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        """Numerically stable attribution fractions phi^p, phi^c, phi^d and proxy psi^w."""
        cfg = get_config()
        eps_floor = float(cfg["attribution"]["epsilon"])
        data, keys, parts, s, p_true = _select(ctx, args)
        p = np.asarray(args["p_pathing_in"], dtype=float) if args.get("p_pathing_in") else (
            p_true if p_true is not None else pathing_field(data.params)[[data.index_of(k) for k in keys]] / 2.0
        )
        d = decompose(s, p)

        pa = np.abs(p)
        ca = np.abs(d["c_baseline"])
        wa = np.abs(d["w_drift"])
        a = pa + ca + wa + eps_floor

        phi_p, phi_c, phi_d = pa / a, ca / a, wa / a

        n_star = int(args.get("target_part", max(parts)))
        n_idx = parts.index(n_star)
        s_hat = p + d["c_baseline"] + d["b_drift"] * (n_star - 1)
        psi_w = d["w_eps"] / (np.abs(s_hat) + eps_floor)

        low_conf = psi_w > float(cfg["critic"]["safety"]["max_variability_proxy"])
        return ToolResult(
            output_ref=_ref("rb_compute_attribution_fractions", args, state),
            tool="rb_compute_attribution_fractions", step=state.turn,
            values={
                "pair_keys": keys,
                "phi_pathing": list(map(float, phi_p)),
                "phi_compliance": list(map(float, phi_c)),
                "phi_drift": list(map(float, phi_d)),
                "psi_variability": list(map(float, psi_w)),
                "a_k_in": list(map(float, a)),
                "target_part": n_star,
                "epsilon_floor": eps_floor,
                "low_confidence_keys": [k for k, flag in zip(keys, low_conf) if flag],
                "definition": "a_k = |p_k| + |c_k| + |b_k (n~-1)| + eps ; "
                              "phi^{p,c,d} = {p,c,w}^a / a_k ; "
                              "psi^w = w^eps / (|s_hat(n*)| + eps)",
            },
            table=pd.DataFrame({"pair_key": keys, "phi_p": phi_p, "phi_c": phi_c,
                                "phi_d": phi_d, "psi_w": psi_w}),
        )

    common = {"pair_keys": None, "pair_start": None, "pair_end": None,
              "parts": None, "part_start": None, "part_end": None, "p_pathing_in": None}
    reg.tool(rb_compute_pathing_dev, "rb_compute_pathing_dev", "pathing_projection",
             "Project RMVM path-tracking error onto inspection keys; return p_k = v_k/2.",
             optional_args=dict(common))
    reg.tool(rb_compute_wear_drift, "rb_compute_wear_drift", "drift_variability_proxies",
             "Least-squares drift slope b_k and drift magnitude w_k^d.",
             optional_args=dict(common))
    reg.tool(rb_compute_process_variability, "rb_compute_process_variability",
             "drift_variability_proxies", "Residual dispersion w_k^eps (requires N >= 3).",
             optional_args=dict(common))
    reg.tool(rb_compute_residual_systematic, "rb_compute_residual_systematic",
             "drift_variability_proxies", "Baseline systematic term c_k and residual at target n*.",
             optional_args={**common, "target_part": None})
    reg.tool(rb_compute_attribution_fractions, "rb_compute_attribution_fractions",
             "attribution_metrics", "Stable attribution fractions phi^p, phi^c, phi^d, psi^w.",
             optional_args={**common, "target_part": None})
