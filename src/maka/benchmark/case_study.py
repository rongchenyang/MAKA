"""The end-to-end case study of Section 5 -- Tables 4 to 7 and Figure 8.

Section 5 closes "with an end-to-end case study that follows a complete MAKA loop from
digital twin evidence and inspection measurements to a staged compensation plan that is
verified in a high-fidelity digital twin prior to any shop-floor deployment", and the four
example tables print the four CLI prompts this module replays verbatim:

``Table 4``  "load './Inspection_Aggregated.csv' and give me compensation for parts 4 to 16"
``Table 5``  "analyze the simulation results and give the process parameters with the lowest
              deviation and then list any potential considerations when using these parameters"
``Table 6``  "analyze the tool wear percentage ranges and explain what can be shown by the
              plot (parts 4 to 20)"
``Table 7``  "causes of this deflection for the rotor blade"

Every number therefore comes out of the Table 2 tools called through the eight-step loop --
the same path a real query takes -- and is written next to the value the paper prints.  The
paper's Table 4/6/7 tables are read off plots and its Figure 7 grid is a ThirdWave field, so
the deflection module's calibrated surrogate stands in for both: ``fit_to_reference`` places
the twelve printed displacements of Figure 7 on the surrogate, and the staged plan of Figure
8 is then reduced by subtracting the decomposition terms in the order the paper gives them:

    Baseline                     s_k
    Corrected Pathing Deviation  s_k - p_k            toolpath update
    Reduced Deflection           - c_k                parameter tuning
    Tool Wear Compensated        - w_k^d              bounded drift offsets

which is how the deviation magnitude is carried from the 1e-2 in band to the 1e-3 in band
"by targeting distinct contributors in sequence, while using drift and variability as a
safeguard against applying aggressive offsets in unstable regions".
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np
import pandas as pd

from ..data.paper_reference import (FIGURE_7_DISPLACEMENT, FIGURE_7_HEADERS,
                                    FIGURE_8_COLORBAR, TABLE_4_COMPENSATION, TABLE_5_LOWEST,
                                    TABLE_5_LOWEST_ACTUAL, TABLE_5_LOWEST_ACTUAL_AT,
                                    TABLE_5_LOWEST_AT, TABLE_6_WEAR_PCT, TABLE_7_DEFLECTION_PCT)
from ..physics.cutting import ParameterSet
from ..physics.deflection import DeflectionSurrogate, fit_to_reference
from ..physics.geometry import FORCE_CALCULATION_LOCATIONS, PAIRS
from ..runtime import Runtime, build_orchestrator
from ..state import State

# Section 5: the four prompts are printed as CLI transcripts in Tables 4 to 7.
PROMPT_COMPENSATION = ("load './Inspection_Aggregated.csv' and give me compensation "
                       "for parts 4 to 16")
PROMPT_SIMULATION = ("analyze the simulation results and give the process parameters with the "
                     "lowest deviation and then list any potential considerations when using "
                     "these parameters")
PROMPT_WEAR = ("analyze the tool wear percentage ranges and explain what can be shown by the "
               "plot (parts 4 to 20)")
PROMPT_DEFLECTION = "causes of this deflection for the rotor blade"

TABLE_4_PARTS = range(4, 17)
TABLE_6_PARTS = range(4, 21)

# The six force-calculation locations of Figure 7 a) are the three most-root pairs, read once
# on the pressure side and once on the suction side (inspection points 4, 3, 2, 17, 18, 19).
FIGURE_7_SLOTS = [(key, side) for _, key, side in FORCE_CALCULATION_LOCATIONS]

# Section 4.2: the two parameter sets Figure 7 compares, Siemens NX versus machinist practice.
FIGURE_7_SETS = {
    "top": ParameterSet(sfm=60.0, feed_per_tooth_in=0.0041, spindle_rpm=917, feed_rate_ipm=22.8),
    "bottom": ParameterSet(sfm=240.0, feed_per_tooth_in=0.0007, spindle_rpm=3667,
                           feed_rate_ipm=15.4),
}


@dataclass
class LoopRecord:
    """One paper prompt as the loop actually answered it."""
    table: str
    prompt: str
    answer: str
    decision: str
    turns: int
    route: str
    n_calls: int
    runtime_s: float
    provenance_refs: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {"table": self.table, "prompt": self.prompt, "decision": self.decision,
                "turns": self.turns, "route": self.route, "n_calls": self.n_calls,
                "runtime_s": round(self.runtime_s, 3), "answer": self.answer,
                "provenance_refs": self.provenance_refs}


@dataclass
class CaseStudy:
    compensation: pd.DataFrame        # Table 4
    simulation: dict[str, Any]        # Table 5
    wear_envelope: pd.DataFrame       # Table 6
    deflection: dict[str, Any]        # Table 7
    stages: pd.DataFrame              # Figure 8
    loops: list[LoopRecord] = field(default_factory=list)
    surrogate_fit_r2: float = 0.0

    def tables(self) -> dict[str, pd.DataFrame]:
        return {
            "table_4_compensation": self.compensation,
            "table_6_wear_envelope": self.wear_envelope,
            "figure_8_stages": self.stages,
            "loop_transcripts": pd.DataFrame([l.as_dict() for l in self.loops]),
            "table_5_simulation": pd.DataFrame(self.simulation["grid"]),
            "table_7_deflection": pd.DataFrame(self.deflection["envelope"]),
        }

    def as_dict(self) -> dict[str, Any]:
        return {
            "protocol": "case_study",
            "loops": [l.as_dict() for l in self.loops],
            "table_4": self.compensation.to_dict(orient="records"),
            "table_5": {k: v for k, v in self.simulation.items() if k != "grid"},
            "table_5_grid": self.simulation["grid"],
            "table_6": self.wear_envelope.to_dict(orient="records"),
            "table_7": {**{k: v for k, v in self.deflection.items() if k != "envelope"},
                        "envelope": self.deflection["envelope"]},
            "figure_8": self.stages.to_dict(orient="records"),
            "surrogate_fit_r2": round(self.surrogate_fit_r2, 4),
            "loop_runtime_s": round(sum(l.runtime_s for l in self.loops) / max(1, len(self.loops)), 3),
        }


# --- the four tables -------------------------------------------------------------------
def _tool(rt: Runtime, name: str, args: dict[str, Any], state: State, step: int = 1):
    return rt.orchestrator.registry.execute(name, args, rt.orchestrator.ctx, state, step=step)


def compensation_table(rt: Runtime, parts: Sequence[int] = TABLE_4_PARTS) -> pd.DataFrame:
    """Table 4: ``t_k = [Trc, Tlc]`` over a selected part window, with the paper beside it."""
    state = State()
    keys = list(rt.dataset.pair_keys)
    window = [f"{p}+{p + 15}" for p in parts if f"{p}+{p + 15}" in keys]
    drift = _tool(rt, "rb_compute_wear_drift", {"pair_keys": window}, state)
    comp = _tool(rt, "rb_compute_pair_tool_comp",
                 {"pair_keys": window, "source": "drift", "w_drift_in": drift.values["w_drift_in"]},
                 state, step=2)
    rows = [{
        "pair_key": k, "Trc_in": round(float(t), 6), "Tlc_in": round(float(l), 6),
        "paper_Trc_in": TABLE_4_COMPENSATION.get(k, (np.nan, np.nan))[0],
        "paper_Tlc_in": TABLE_4_COMPENSATION.get(k, (np.nan, np.nan))[1],
    } for k, t, l in zip(comp.values["pair_keys"], comp.values["Trc_in"],
                         comp.values["Tlc_in"])]
    frame = pd.DataFrame(rows)
    frame["Tlc_over_Trc"] = (frame.Tlc_in / frame.Trc_in).round(4)
    return frame


def _row_reference() -> dict[str, dict[str, float]]:
    """Figure 7's twelve displacements collapsed onto the three pairs they belong to.

    The surrogate resolves a displacement per inspection pair, while the figure prints one
    per *face* of that pair (pressure and suction), so the two faces are averaged before the
    calibration.  The within-pair asymmetry the figure shows is a fixturing and engagement
    detail the pair-level surrogate deliberately does not fit.
    """
    out: dict[str, dict[str, float]] = {}
    for row in ("top", "bottom"):
        per_pair: dict[str, list[float]] = {}
        for i, (key, _) in enumerate(FIGURE_7_SLOTS, start=1):
            per_pair.setdefault(key, []).append(FIGURE_7_DISPLACEMENT[row][f"Pt.{i}"])
        out[row] = {k: float(np.mean(v)) for k, v in per_pair.items()}
    return out


def simulation_grid(rt: Runtime) -> dict[str, Any]:
    """Table 5: the Figure 7 grid on the calibrated surrogate, plus KG-grounded cautions."""
    pairs_by_key = {p.key: p for p in PAIRS}
    surrogate, scales, r2 = fit_to_reference(_row_reference(), pairs_by_key, FIGURE_7_SETS)

    grid = []
    for row in ("top", "bottom"):
        params = FIGURE_7_SETS[row]
        head = FIGURE_7_HEADERS[row]
        engaged = DeflectionSurrogate(surrogate.scale_q, scales[row])
        values = {f"Pt.{i}": float(engaged.displacement(pairs_by_key[key], params))
                  for i, (key, _) in enumerate(FIGURE_7_SLOTS, start=1)}
        grid.append({
            "row": row, "SFM": head["SFM"], "feed_per_tooth": head["feed_per_tooth"],
            "spindle_rpm": head["spindle_rpm"], "feed_rate_ipm": head["feed_rate_ipm"],
            **{f"repro_{k}": round(v, 5) for k, v in values.items()},
            **{f"paper_{k}": FIGURE_7_DISPLACEMENT[row][k] for k in values},
            "repro_min_in": round(min(values.values()), 5),
            "repro_min_at": min(values, key=values.get),
            "paper_min_in": TABLE_5_LOWEST[row],
            "paper_min_at": TABLE_5_LOWEST_AT[row],
            # Table 5 reports what the multimodal agent read off Simulation_results.png;
            # argmin'ing the twelve printed labels disagrees with it in the top row.
            "paper_printed_min_in": TABLE_5_LOWEST_ACTUAL[row],
            "paper_printed_min_at": TABLE_5_LOWEST_ACTUAL_AT[row],
        })
    candidate = min(grid, key=lambda g: g["repro_min_in"])
    sensitivity = DeflectionSurrogate(
        surrogate.scale_q, scales[candidate["row"]]).sensitivity(FIGURE_7_SETS[candidate["row"]])
    considerations = _tool(rt, "kg_retrieve", {"query": PROMPT_SIMULATION}, State())
    return {
        "grid": grid,
        "fit_r2": round(r2, 4),
        "candidate_row": candidate["row"],
        "candidate_parameters": {k: candidate[k] for k in
                                 ("SFM", "feed_per_tooth", "spindle_rpm", "feed_rate_ipm")},
        "candidate_min_displacement_in": candidate["repro_min_in"],
        "candidate_min_at": candidate["repro_min_at"],
        "engagement_scale_per_row": {k: round(v, 3) for k, v in scales.items()},
        "sensitivity": {k: (round(v, 6) if isinstance(v, float) else v)
                        for k, v in sensitivity.items()},
        "considerations": list(considerations.values.get("claims", []))[:6],
        "consideration_ids": list(considerations.values.get("evidence_ids", []))[:6],
        "surrogate_resolution": ("one displacement per inspection pair; Figure 7 prints one per "
                                "pressure/suction face of that pair"),
    }


def _part_resolved_shares(rt: Runtime, window: Sequence[str], parts: Sequence[int],
                          ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The Section 3.5 terms evaluated at every part of the window, as signed percentages.

    ``rb_compute_attribution_fractions`` deliberately reports one stable triple per pair,
    built from ``|p_k|``, ``|c_k|`` and ``|w_k^d|``; the paper's Tables 6 and 7 instead plot
    an *envelope* of a normalised percentage across the part window, so the case study
    re-resolves the same three terms at each part index, ``b_k (n - 1)`` being the one that
    actually moves.  The compliance share is kept signed -- the paper's Figure 7 companion
    plot prints negative deflection percentages, which is a compliance term acting against
    the measured deviation rather than an unphysical negative magnitude.
    """
    state = State()
    path = _tool(rt, "rb_compute_pathing_dev", {"pair_keys": window}, state)
    drift = _tool(rt, "rb_compute_wear_drift",
                  {"pair_keys": window, "p_pathing_in": path.values["p_pathing_in"]},
                  state, step=2)
    resid = _tool(rt, "rb_compute_residual_systematic",
                  {"pair_keys": window, "target_part": int(max(parts)),
                   "p_pathing_in": path.values["p_pathing_in"]}, state, step=3)

    p = np.abs(np.asarray(path.values["p_pathing_in"], dtype=float))[:, None]
    c = np.asarray(resid.values["c_baseline_in"], dtype=float)[:, None]
    b = np.asarray(drift.values["b_drift_in_per_part"], dtype=float)[:, None]
    d = b * (np.asarray(parts, dtype=float) - 1.0)[None, :]
    denominator = p + np.abs(c) + np.abs(d) + 1e-12
    return (np.asarray(window),
            100.0 * d / denominator,
            100.0 * c / denominator)


def wear_envelope(rt: Runtime, parts: Sequence[int] = TABLE_6_PARTS) -> pd.DataFrame:
    """Table 6: the drift-based wear envelope, per pair, over a part window.

    Section 5 reads this plot as "an envelope over the evaluated part window that summarizes
    systematic evolution across parts", where "the separation between the curves provides an
    empirical indication of instability".  The envelope is therefore the drift share
    ``100 b_k (n - 1) / (|p_k| + |c_k| + |b_k (n - 1)|)`` over the window, min and max over n.
    """
    keys = list(rt.dataset.pair_keys)
    window = [f"{p}+{p + 15}" for p in parts if f"{p}+{p + 15}" in keys]
    used = [p for p in rt.dataset.parts if p in set(parts)]
    _, drift_share, _ = _part_resolved_shares(rt, window, used)

    var = _tool(rt, "rb_compute_process_variability", {"pair_keys": window}, State())
    w_eps = list(map(float, var.values.get("w_eps_in", [])))
    rows = []
    for i, key in enumerate(window):
        lo, hi = float(drift_share[i].min()), float(drift_share[i].max())
        rows.append({
            "pair_key": key, "wear_min_pct": round(lo, 2), "wear_max_pct": round(hi, 2),
            "envelope_width_pct": round(hi - lo, 2),
            "paper_min_pct": TABLE_6_WEAR_PCT.get(key, (np.nan, np.nan))[0],
            "paper_max_pct": TABLE_6_WEAR_PCT.get(key, (np.nan, np.nan))[1],
            "w_eps_in": round(w_eps[i], 6) if i < len(w_eps) else None,
        })
    return pd.DataFrame(rows)


def deflection_explanation(rt: Runtime) -> dict[str, Any]:
    """Table 7: the compliance share envelope per pair, and the triples that explain it."""
    keys = list(rt.dataset.pair_keys)
    used = list(rt.dataset.parts)
    _, _, compliance_share = _part_resolved_shares(rt, keys, used)
    envelope = [{
        "pair_key": key,
        "deflection_min_pct": round(float(row.min()), 2),
        "deflection_max_pct": round(float(row.max()), 2),
        "paper_min_pct": TABLE_7_DEFLECTION_PCT.get(key, (np.nan, np.nan))[0],
        "paper_max_pct": TABLE_7_DEFLECTION_PCT.get(key, (np.nan, np.nan))[1],
    } for key, row in zip(keys, compliance_share)]

    attribution = _tool(rt, "rb_compute_attribution_fractions", {"pair_keys": keys}, State())
    retrieval = _tool(rt, "kg_retrieve", {"query": PROMPT_DEFLECTION}, State())
    return {
        "envelope": envelope,
        "primary_mechanism": (retrieval.values.get("claims") or [""])[0],
        "supporting_factors": list(retrieval.values.get("claims", []))[:5],
        "evidence_ids": list(retrieval.values.get("evidence_ids", []))[:5],
        "phi_pathing": [round(float(v), 3) for v in attribution.values["phi_pathing"]],
        "phi_compliance": [round(float(v), 3) for v in attribution.values["phi_compliance"]],
        "phi_drift": [round(float(v), 3) for v in attribution.values["phi_drift"]],
        "psi_variability": [round(float(v), 3) for v in attribution.values["psi_variability"]],
        "low_confidence_keys": list(attribution.values["low_confidence_keys"]),
    }


# --- Figure 8 --------------------------------------------------------------------------
def staged_compensation(rt: Runtime) -> pd.DataFrame:
    """Figure 8: the deviation magnitude after each staged action, in the paper's order.

    Section 3.5 splits the deviation into ``p_k`` (pathing), ``c_k`` (systematic compliance)
    and ``b_k (n - ntilde)`` (drift) on top of a dispersion term ``eps_k``.  The staged plan
    removes the first three in sequence and cannot remove the last one, which is why the
    paper's fourth colourbar sits at 1.5e-3 in rather than at zero.
    """
    state = State()
    keys = list(rt.dataset.pair_keys)
    mean = _tool(rt, "rb_compute_average", {"pair_keys": keys}, state)
    path = _tool(rt, "rb_compute_pathing_dev", {"pair_keys": keys}, state, step=2)
    drift = _tool(rt, "rb_compute_wear_drift",
                  {"pair_keys": keys, "p_pathing_in": path.values["p_pathing_in"]},
                  state, step=3)
    resid = _tool(rt, "rb_compute_residual_systematic",
                  {"pair_keys": keys, "target_part": int(rt.dataset.parts[-1]),
                   "p_pathing_in": path.values["p_pathing_in"]}, state, step=4)
    var = _tool(rt, "rb_compute_process_variability",
                {"pair_keys": keys, "p_pathing_in": path.values["p_pathing_in"]},
                state, step=5)

    s = np.abs(np.asarray(mean.values["s_bar_k"], dtype=float))
    p = np.abs(np.asarray(path.values["p_pathing_in"], dtype=float))
    w = np.abs(np.asarray(drift.values["w_drift_in"], dtype=float))
    c = np.abs(np.asarray(resid.values["c_baseline_in"], dtype=float))
    eps = np.abs(np.asarray(var.values["w_eps_in"], dtype=float))

    stages = [
        ("Baseline", s, "inspection deviation s_k relative to the nominal CAD surface",
         "rb_compute_average"),
        ("Corrected Pathing Deviation", np.abs(s - p),
         "toolpath update removes the path-tracking component p_k = v_k / 2",
         "rb_compute_pathing_dev"),
        ("Reduced Deflection", np.abs(s - p - c),
         "parameter tuning towards the twin's low-compliance set removes c_k",
         "rb_compute_residual_systematic"),
        ("Tool Wear Compensated", np.maximum(np.abs(s - p - c - w), eps),
         "bounded drift offsets t_k remove w_k^d; the dispersion w_k^eps is not compensable",
         "rb_compute_process_variability"),
    ]
    rows = []
    for name, remaining, note, tool in stages:
        rows.append({
            "stage": name,
            "repro_max_in": round(float(remaining.max()), 6),
            "repro_mean_in": round(float(remaining.mean()), 6),
            "repro_order_of_magnitude": int(np.floor(np.log10(max(remaining.mean(), 1e-12)))),
            "paper_colorbar_max_in": FIGURE_8_COLORBAR.get(name),
            "removed_by": tool,
            "action": note,
        })
    return pd.DataFrame(rows)


# --- the loop transcripts ---------------------------------------------------------------
def _loop_record(rt: Runtime, table: str, prompt: str, **selection: Any) -> LoopRecord:
    started = time.perf_counter()
    result = rt.orchestrator.ask(prompt, **selection)
    return LoopRecord(
        table=table, prompt=prompt, answer=result.answer, decision=result.decision,
        turns=result.turns,
        route=(result.route.agent_id if result.route else "?"),
        n_calls=(result.analysis.n_calls if result.analysis else 0),
        runtime_s=time.perf_counter() - started,
        provenance_refs=(result.analysis.provenance_refs if result.analysis
                         else list(result.evidence.evidence_ids if result.evidence else [])),
    )


def run(profile: str | None = "GPT-OSS-20b", *, seed: int | None = None,
        config: dict[str, Any] | None = None, with_kg: bool = True) -> CaseStudy:
    """Replay the Section 5 case study end to end on one model profile."""
    rt = build_orchestrator(profile=profile, seed=seed, config=config, with_kg=with_kg)

    loops = [
        _loop_record(rt, "Table 4", PROMPT_COMPENSATION, intent="compensation",
                     parts=list(TABLE_4_PARTS)),
        _loop_record(rt, "Table 5", PROMPT_SIMULATION, intent="explain_with_kg",
                     retrieval_query=PROMPT_SIMULATION),
        _loop_record(rt, "Table 6", PROMPT_WEAR, intent="variability",
                     parts=list(TABLE_6_PARTS)),
        _loop_record(rt, "Table 7", PROMPT_DEFLECTION, intent="evidence",
                     retrieval_query=PROMPT_DEFLECTION),
    ]
    simulation = simulation_grid(rt)
    return CaseStudy(
        compensation=compensation_table(rt),
        simulation=simulation,
        wear_envelope=wear_envelope(rt),
        deflection=deflection_explanation(rt),
        stages=staged_compensation(rt),
        loops=loops,
        surrogate_fit_r2=simulation["fit_r2"],
    )


def write(case: CaseStudy, out_dir: str = "results/case_study") -> list[str]:
    from ..config import project_path
    path = project_path(out_dir)
    path.mkdir(parents=True, exist_ok=True)
    written = []
    for name, frame in case.tables().items():
        target = path / f"{name}.csv"
        frame.to_csv(target, index=False)
        written.append(str(target))
    import json
    (path / "case_study.json").write_text(
        json.dumps(case.as_dict(), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return written


def main(argv: Sequence[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Replay the Section 5 case study.")
    parser.add_argument("--profile", default="GPT-OSS-20b")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--no-kg", dest="with_kg", action="store_false",
                        help="drop the Knowledge Graph agent (the no-KG arm of protocol 3)")
    args = parser.parse_args(argv)

    case = run(args.profile, seed=args.seed, with_kg=args.with_kg)
    for target in write(case):
        print(target)
    print("\nFigure 8, staged compensation (reproduced vs the paper's colourbar):")
    print(case.stages[["stage", "repro_max_in", "repro_mean_in",
                       "paper_colorbar_max_in"]].to_string(index=False))
    print("\nloop runtime per query: "
          f"{sum(l.runtime_s for l in case.loops) / len(case.loops):.2f} s "
          "(paper: 4.3 s)")
    return 0


__all__ = ["CaseStudy", "LoopRecord", "compensation_table", "deflection_explanation",
           "main", "run", "simulation_grid", "staged_compensation", "wear_envelope", "write"]

if __name__ == "__main__":
    raise SystemExit(main())
