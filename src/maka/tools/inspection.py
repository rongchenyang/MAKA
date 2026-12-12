"""Data-loading tools (Table 2, category "Data loading").

``compute_inspection_pairs``  - "Load scan-based inspection measurements, construct paired
pressure and suction statistics, and return cached normalized subsets for selected parts
and pair keys."

``fetch_inspection_slices``   - "The tool fetch_inspection_slices returns selected subsets
and caches normalized representations."
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ..constants import PAIR_INDEX_END, PAIR_INDEX_START, pair_key
from ..provenance import make_output_ref
from ..state import State
from .registry import ToolContext, ToolRegistry, ToolResult


def resolve_pair_keys(args: dict[str, Any], all_keys: list[str]) -> list[str]:
    """Accept an explicit key list, a start/end index range, or nothing (= all pairs)."""
    if args.get("pair_keys"):
        keys = list(args["pair_keys"])
        unknown = [k for k in keys if k not in all_keys]
        if unknown:
            raise ValueError(f"unknown pair keys: {unknown}")
        return [k for k in all_keys if k in set(keys)]
    start = args.get("pair_start", PAIR_INDEX_START)
    end = args.get("pair_end", PAIR_INDEX_END)
    wanted = {pair_key(i) for i in range(int(start), int(end) + 1)}
    return [k for k in all_keys if k in wanted]


def resolve_parts(args: dict[str, Any], all_parts: list[int]) -> list[int]:
    if args.get("parts"):
        parts = [int(p) for p in args["parts"]]
        unknown = [p for p in parts if p not in all_parts]
        if unknown:
            raise ValueError(f"unknown part indices: {unknown}")
        return parts
    start = args.get("part_start", min(all_parts))
    end = args.get("part_end", max(all_parts))
    return [p for p in all_parts if int(start) <= p <= int(end)]


def _indices(keys: list[str], parts: list[int], ds) -> tuple[list[int], list[int]]:
    return [ds.index_of(k) for k in keys], [ds.part_index(p) for p in parts]


def register(reg: ToolRegistry) -> None:
    ds = None  # resolved from ctx at call time

    def compute_inspection_pairs(args: dict[str, Any], ctx: ToolContext, state: State) -> ToolResult:
        data = ctx.dataset
        if data is None:
            raise RuntimeError("no inspection dataset loaded into state")

        keys = resolve_pair_keys(args, data.pair_keys)
        parts = resolve_parts(args, data.parts)
        ki, pi = _indices(keys, parts, data)

        dp = data.delta_pressure[np.ix_(ki, pi)]
        dsv = data.delta_suction[np.ix_(ki, pi)]
        v = dp + dsv
        s = v / 2.0

        step = state.turn
        ref = make_output_ref("compute_inspection_pairs", {"keys": keys, "parts": parts}, step)
        state.cache("inspection_pairs", {"keys": keys, "parts": parts, "v": v, "s": s})
        state.log("tool", "compute_inspection_pairs", n_pairs=len(keys), n_parts=len(parts))

        table = pd.DataFrame(
            {
                "pair_key": keys,
                "mean_v_in": v.mean(axis=1),
                "mean_s_in": s.mean(axis=1),
                "std_v_in": v.std(axis=1, ddof=1),
                "min_v_in": v.min(axis=1),
                "max_v_in": v.max(axis=1),
            }
        )
        return ToolResult(
            output_ref=ref,
            tool="compute_inspection_pairs",
            step=step,
            values={
                "pair_keys": keys,
                "parts": parts,
                "v_combined": v,
                "s_per_surface": s,
                "delta_pressure": dp,
                "delta_suction": dsv,
                "n_pairs": len(keys),
                "n_parts": len(parts),
            },
            table=table,
        )

    def fetch_inspection_slices(args: dict[str, Any], ctx: ToolContext, state: State) -> ToolResult:
        data = ctx.dataset
        keys = resolve_pair_keys(args, data.pair_keys)
        parts = resolve_parts(args, data.parts)
        ki, pi = _indices(keys, parts, data)

        s = data.s[np.ix_(ki, pi)]
        normalize = bool(args.get("normalize", False))
        view = s
        if normalize:
            # "caches normalized representations" - per-pair, zero-mean/unit-range over parts
            mu = s.mean(axis=1, keepdims=True)
            rng = np.ptp(s, axis=1, keepdims=True)
            rng[rng == 0.0] = 1.0
            view = (s - mu) / rng

        step = state.turn
        ref = make_output_ref("fetch_inspection_slices", {"keys": keys, "parts": parts}, step)
        state.cache(f"slice:{','.join(keys[:3])}...", view)

        return ToolResult(
            output_ref=ref,
            tool="fetch_inspection_slices",
            step=step,
            values={
                "pair_keys": keys,
                "parts": parts,
                "s_per_surface": view,
                "normalized": normalize,
                "shape": list(view.shape),
            },
        )

    reg.tool(
        compute_inspection_pairs,
        name="compute_inspection_pairs",
        category="data_loading",
        description="Load scan measurements and build paired pressure/suction statistics.",
        optional_args={"pair_keys": None, "pair_start": None, "pair_end": None,
                       "parts": None, "part_start": None, "part_end": None},
    )
    reg.tool(
        fetch_inspection_slices,
        name="fetch_inspection_slices",
        category="data_loading",
        description="Return selected inspection subsets and cache normalized representations.",
        optional_args={"pair_keys": None, "pair_start": None, "pair_end": None,
                       "parts": None, "part_start": None, "part_end": None, "normalize": False},
    )
