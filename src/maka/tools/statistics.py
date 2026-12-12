"""Statistics and indexing tools (Table 2, category "Statistics and indexing").

"Provide per-pair values and summary statistics and assign spanwise level and
within-level position indices used for aggregation."
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ..constants import pair_key
from ..physics.geometry import PAIRS, level_of, position_in_level_of
from ..provenance import make_output_ref
from .inspection import resolve_pair_keys, resolve_parts
from .registry import ToolContext, ToolRegistry, ToolResult

PAIR_BY_KEY = {p.key: p for p in PAIRS}


def _matrix(ctx: ToolContext, args: dict[str, Any]) -> tuple[np.ndarray, list[str], list[int]]:
    """Return the (K x N) per-surface deviation matrix for the requested selection."""
    data = ctx.dataset
    keys = resolve_pair_keys(args, data.pair_keys)
    parts = resolve_parts(args, data.parts)
    ki = [data.index_of(k) for k in keys]
    pi = [data.part_index(p) for p in parts]
    field = args.get("field", "s_per_surface")
    source = {"s_per_surface": data.s, "v_combined": data.v,
              "delta_pressure": data.delta_pressure, "delta_suction": data.delta_suction}[field]
    return source[np.ix_(ki, pi)], keys, parts


def _ref(tool: str, args: dict[str, Any], state) -> str:
    return make_output_ref(tool, {k: v for k, v in args.items() if k != "field"}, state.turn)


def register(reg: ToolRegistry) -> None:
    def rb_compute_values(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        m, keys, parts = _matrix(ctx, args)
        agg = args.get("aggregate", "mean")
        axis = int(args.get("axis", 1))     # numpy axis: 0 -> per part, 1 -> per pair
        fn = {"mean": np.mean, "median": np.median, "min": np.min,
              "max": np.max, "sum": np.sum,
              "rms": lambda a: np.sqrt(np.mean(a**2, axis=axis))}
        if agg not in fn:
            raise ValueError(f"unsupported aggregate '{agg}'")
        values = fn[agg](m, axis=axis) if agg != "rms" else fn[agg](m)
        labels = parts if axis == 0 else keys
        return ToolResult(
            output_ref=_ref("rb_compute_values", args, state),
            tool="rb_compute_values", step=state.turn,
            values={"aggregate": agg, "labels": labels, "values": list(map(float, values)),
                    "units": "in"},
            table=pd.DataFrame({"label": labels, agg: values}),
        )

    def rb_compute_average(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        m, keys, parts = _matrix(ctx, args)
        per_pair = m.mean(axis=1)
        per_part = m.mean(axis=0)
        return ToolResult(
            output_ref=_ref("rb_compute_average", args, state),
            tool="rb_compute_average", step=state.turn,
            values={
                "pair_keys": keys,
                "mean_per_pair_in": list(map(float, per_pair)),
                "mean_per_part_in": list(map(float, per_part)),
                "grand_mean_in": float(m.mean()),
                "s_bar_k": list(map(float, per_pair)),   # s_bar_k of Section 3.5
            },
            table=pd.DataFrame({"pair_key": keys, "s_bar_in": per_pair}),
        )

    def rb_compute_std_dev(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        m, keys, parts = _matrix(ctx, args)
        ddof = int(args.get("ddof", 1))
        if m.shape[1] <= ddof:
            raise ValueError("not enough parts to compute std with this ddof")
        # the per-part dispersion is taken along the pair axis, so it needs its own sample
        # count; with a single pair selected it is undefined rather than zero
        per_part = m.std(axis=0, ddof=ddof) if m.shape[0] > ddof else []
        return ToolResult(
            output_ref=_ref("rb_compute_std_dev", args, state),
            tool="rb_compute_std_dev", step=state.turn,
            values={"pair_keys": keys, "std_per_pair_in": list(map(float, m.std(axis=1, ddof=ddof))),
                    "std_per_part_in": list(map(float, per_part)),
                    "ddof": ddof},
            table=pd.DataFrame({"pair_key": keys, "std_in": m.std(axis=1, ddof=ddof)}),
        )

    def rb_compute_level(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        keys = resolve_pair_keys(args, ctx.dataset.pair_keys)
        levels = [level_of(k) for k in keys]
        grouped: dict[int, list[str]] = {}
        for k, lv in zip(keys, levels):
            grouped.setdefault(lv, []).append(k)
        return ToolResult(
            output_ref=_ref("rb_compute_level", args, state),
            tool="rb_compute_level", step=state.turn,
            values={"pair_keys": keys, "levels": levels,
                    "level_names": {1: "platform_root", 2: "mid_span", 3: "tip_leading_edge"},
                    "groups": grouped},
            table=pd.DataFrame({"pair_key": keys, "level": levels}),
        )

    def rb_compute_position_in_level(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        keys = resolve_pair_keys(args, ctx.dataset.pair_keys)
        rows = [{"pair_key": k, "level": level_of(k), "position_in_level": position_in_level_of(k),
                 "span": PAIR_BY_KEY[k].span, "pressure_point": PAIR_BY_KEY[k].pressure_point,
                 "suction_point": PAIR_BY_KEY[k].suction_point} for k in keys]
        df = pd.DataFrame(rows)
        return ToolResult(
            output_ref=_ref("rb_compute_position_in_level", args, state),
            tool="rb_compute_position_in_level", step=state.turn,
            values={"pair_keys": keys, "levels": df["level"].tolist(),
                    "positions": df["position_in_level"].tolist()},
            table=df,
        )

    common = {"pair_keys": None, "pair_start": None, "pair_end": None,
              "parts": None, "part_start": None, "part_end": None}
    for fn, name, desc in (
        (rb_compute_values, "rb_compute_values", "Per-pair values with a chosen aggregate."),
        (rb_compute_average, "rb_compute_average", "Mean per-surface deviation per pair and per part."),
        (rb_compute_std_dev, "rb_compute_std_dev", "Dispersion per pair and per part."),
        (rb_compute_level, "rb_compute_level", "Assign the spanwise level index of each pair."),
        (rb_compute_position_in_level, "rb_compute_position_in_level",
         "Assign the within-level position index of each pair."),
    ):
        opts = dict(common)
        if name == "rb_compute_values":
            opts.update({"aggregate": "mean", "axis": 1, "field": "s_per_surface"})
        elif name in ("rb_compute_average", "rb_compute_std_dev"):
            opts.update({"field": "s_per_surface"})
        if name == "rb_compute_std_dev":
            opts["ddof"] = 1
        reg.tool(fn, name=name, category="statistics_indexing", description=desc, optional_args=opts)
