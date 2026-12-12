"""One entry point for the three Section 4.4 protocols, writing tables to ``results/``.

Every run lands on disk in a machine-readable form and in the CSV the reproduction report
reads, and every reproduced metric is written next to the number the paper reports for the
same model, so the delta table -- not a chart -- is the primary artefact:

    results/summary.csv                 profile x protocol x metric: reproduced / reported / delta
    results/<protocol>__<model>.json    the full trial records
    results/<protocol>__<model>__<table>.csv
    results/calibration.csv             the mechanism fit and its out-of-sample residual
    results/run_report.json             what ran, on what backend, for how long

Nothing here computes a metric: the three protocol modules do that.  This arranges what
they return, and it never reads a reported number into a computation -- ``reported`` columns
exist only to sit beside the reproduced one.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any, Sequence

import pandas as pd

from ..config import get_config, load_model_profiles, project_path
from ..llm.base import make_llm
from .calibration import calibrate, params_for
from .critic_ablation import run_critic_ablation
from .kg_eval import run_kg_eval
from .questions import kg_questions, tool_use_questions
from .tool_use import run_tool_use

RESULTS_DIR = "results"


def _flatten(nested: dict[str, Any], prefix: str = "") -> dict[str, float]:
    """``{"tool_use_pass_rate": {"L1": {"single": 100.0}}}`` -> ``{"tool_use_pass_rate.L1.single": 100.0}``."""
    out: dict[str, float] = {}
    for key, value in (nested or {}).items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict):
            out.update(_flatten(value, path))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[path] = float(value)
    return out


def _join(reproduced: dict[str, float], reported: dict[str, float],
          aliases: dict[str, str]) -> dict[str, float]:
    """Put the paper's numbers under the names the reproduction uses.

    Section 4.4 reports the same quantity under a different name than the module that
    reproduces it measures ("L1 single-shot pass rate" versus
    ``L1.single_shot.pass_rate_pct``), so the join is written out per metric instead of
    being guessed from a string similarity.
    """
    return {ours: reported[theirs]
            for ours, theirs in aliases.items()
            if ours in reproduced and theirs in reported}


@dataclass
class RunRecord:
    """Everything one benchmark invocation produced, in the shape the writer wants."""

    protocol: str
    profile: str
    reproduced: dict[str, float]
    reported: dict[str, float] = field(default_factory=dict)
    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    records: dict[str, Any] = field(default_factory=dict)
    runtime_s: float = 0.0

    def as_dict(self) -> dict[str, Any]:
        return {
            "protocol": self.protocol,
            "profile": self.profile,
            "reproduced": {k: round(v, 6) for k, v in self.reproduced.items()},
            "reported": self.reported,
            "delta": {k: round(v - self.reported[k], 6)
                      for k, v in self.reproduced.items() if k in self.reported},
            "runtime_s": round(self.runtime_s, 3),
        }


def protocol_tool_use(profile: str, *, per_level: int | None, seed: int | None,
                      modes: Sequence[str], config: dict[str, Any]) -> RunRecord:
    """Section 4.4.1: pass rate per level for one-shot and MAKA-assisted answering."""
    questions = tool_use_questions(per_level=per_level or 25)
    started = time.perf_counter()
    result = run_tool_use(profile, questions, modes=modes, seed=seed, config=config)
    table = result.table()
    metrics = {f"{r['level']}.{r['mode']}.{key}": float(r[key])
               for r in table.to_dict(orient="records")
               for key in ("pass_rate_pct", "mean_tool_f1", "mean_recall",
                           "escalations", "mean_turns", "mean_runtime_s")}
    metrics.update({f"{r['level']}.uplift_pct": float(r["uplift"])
                    for r in result.uplift().to_dict(orient="records")})
    reported = _join(metrics, _flatten(load_model_profiles()["models"].get(profile, {})
                                                .get("reported", {})), {
        "L1.single_shot.pass_rate_pct": "tool_use_pass_rate.L1.single",
        "L2.single_shot.pass_rate_pct": "tool_use_pass_rate.L2.single",
        "L3.single_shot.pass_rate_pct": "tool_use_pass_rate.L3.single",
        "L1.maka.pass_rate_pct": "tool_use_pass_rate.L1.maka",
        "L2.maka.pass_rate_pct": "tool_use_pass_rate.L2.maka",
        "L3.maka.pass_rate_pct": "tool_use_pass_rate.L3.maka",
        "L1.uplift_pct": "tool_use_pass_rate.L1.uplift",
        "L2.uplift_pct": "tool_use_pass_rate.L2.uplift",
        "L3.uplift_pct": "tool_use_pass_rate.L3.uplift",
    })
    return RunRecord("tool_use", profile, metrics, reported,
                     {"table": table, "uplift": result.uplift(),
                      "trials": result.trials_frame()},
                     result.as_dict(), time.perf_counter() - started)


def protocol_critic_ablation(profile: str, *, per_level: int | None, seed: int | None,
                             config: dict[str, Any]) -> RunRecord:
    """Section 4.4.2: the paired critic run over degraded tool sequences."""
    questions = tool_use_questions(per_level=per_level or 25)
    started = time.perf_counter()
    result = run_critic_ablation(profile, questions, seed=seed, config=config)
    summary = result.summary()
    reported = _join(summary, _flatten(load_model_profiles()["models"].get(profile, {})
                                               .get("reported", {})), {
        "critic_f1_without_critic": "critic_f1.without_critic",
        "critic_f1_with_critic": "critic_f1.with_critic",
        "critic_f1_gain": "critic_f1.gain",
        "improved_tools_pct": "critic_recovery.improved_tools_pct",
        "reduced_missing_pct": "critic_recovery.reduced_missing_pct",
        "full_recovery_pct": "critic_recovery.full_recovery_pct",
    })
    return RunRecord("critic_ablation", profile, summary, reported,
                     {"trials": result.trials_frame()}, result.as_dict(),
                     time.perf_counter() - started)


def protocol_kg_eval(profile: str, *, n_questions: int | None, seed: int | None,
                     with_mcq: bool, config: dict[str, Any]) -> RunRecord:
    """Section 4.4.3: the same questions answered with and without ``G_t`` in context."""
    questions = kg_questions(n_questions or 75)
    started = time.perf_counter()
    result = run_kg_eval(profile, questions=questions, with_mcq=with_mcq, seed=seed, config=config)
    summary = result.summary()
    reported = _join(summary, _flatten(load_model_profiles()["models"].get(profile, {})
                                                 .get("reported", {})), {
        "open_ended_gain": "kg_open_ended.gain",
        "open_ended_mean_no_kg": "kg_open_ended.no_kg_mean",
        "open_ended_mean_kg": "kg_open_ended.mean_with_kg",
        "mcq_mean_acc_no_kg": "kg_mcq.no_kg_acc",
        "mcq_mean_acc_kg": "kg_mcq.with_kg_acc",
    })
    tables: dict[str, pd.DataFrame] = {"trials": result.trials_frame()}
    if result.mcq:
        tables["mcq"] = pd.DataFrame(result.mcq)
    return RunRecord("kg_eval", profile, summary, reported, tables, result.as_dict(),
                     time.perf_counter() - started)


def _calibration_row(profile: str, measured: dict[str, float]) -> dict[str, Any]:
    """The two fitted parameters, the L3 prediction they imply, and what the loop measured.

    ``residual_single_L3_pct`` is the out-of-sample test of the mechanism model: the fit sees
    only the one-shot L1 and L2 rates, so a small residual means two parameters were enough
    to place the third level too.
    """
    cal = calibrate(profile)
    row: dict[str, Any] = {
        "profile": profile,
        "n_calls_L1": round(cal.n1, 3), "n_calls_L2": round(cal.n2, 3),
        "n_calls_L3": round(cal.n3, 3),
        "r_step": round(cal.r_step, 4), "o_chain": round(cal.o_chain, 4),
        "reported_single_L1_pct": round(100 * cal.reported["L1"], 2),
        "reported_single_L2_pct": round(100 * cal.reported["L2"], 2),
        "reported_single_L3_pct": round(100 * cal.reported["L3"], 2),
        "predicted_single_L3_pct": round(100 * cal.predicted_l3, 2),
        "residual_single_L3_pct": round(100 * cal.residual_l3, 2),
    }
    extra = params_for(profile)
    row["s_state_implied"] = extra.get("s_state_implied")
    for level, key in (("L1", "L1.maka.pass_rate_pct"), ("L2", "L2.maka.pass_rate_pct"),
                       ("L3", "L3.maka.pass_rate_pct")):
        row[f"measured_maka_{level}_pct"] = (round(measured[key] * 100.0, 2)
                                                if key in measured else None)
    return row


def run_all(*, profiles: Sequence[str] | None = None, quick: bool = False,
            seed: int | None = None, out_dir: str | None = None,
            modes: Sequence[str] = ("single_shot", "maka"),
            with_mcq: bool = True,
            protocols: Sequence[str] = ("tool_use", "critic_ablation", "kg_eval")) -> dict[str, Any]:
    """Run every requested protocol for every profile and write ``results/``."""
    cfg = dict(get_config())
    all_models = list(load_model_profiles()["models"])
    requested = list(profiles) if profiles else all_models
    unknown = [p for p in requested if p not in all_models]
    if unknown:
        raise ValueError(f"unknown model profiles {unknown}; known: {all_models}")
    profiles = requested
    out = project_path(out_dir or RESULTS_DIR)
    out.mkdir(parents=True, exist_ok=True)

    per_level = 6 if quick else None
    critic_per_level = 2 if quick else None
    n_questions = 7 if quick else None

    records: list[RunRecord] = []
    started = time.perf_counter()
    for profile in profiles:
        if "tool_use" in protocols:
            records.append(protocol_tool_use(profile, per_level=per_level, seed=seed,
                                             modes=modes, config=cfg))
        if "critic_ablation" in protocols:
            records.append(protocol_critic_ablation(profile, per_level=critic_per_level, seed=seed,
                                            config=cfg))
        if "kg_eval" in protocols:
            records.append(protocol_kg_eval(profile, n_questions=n_questions, seed=seed,
                                          with_mcq=with_mcq, config=cfg))

    summary = pd.DataFrame([
        {"profile": r.profile, "protocol": r.protocol, "metric": metric,
         "reproduced": round(value, 4),
         "reported": r.reported.get(metric),
         "delta": (round(value - r.reported[metric], 4) if metric in r.reported else None)}
        for r in records for metric, value in r.reproduced.items()
    ])
    summary.to_csv(out / "summary.csv", index=False)

    measured = {r.profile: r.reproduced for r in records if r.protocol == "tool_use"}
    pd.DataFrame([_calibration_row(p, measured.get(p, {})) for p in profiles]).to_csv(
        out / "calibration.csv", index=False)

    for r in records:
        (out / f"{r.protocol}__{r.profile}.json").write_text(
            json.dumps(r.records, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        for name, frame in r.tables.items():
            frame.to_csv(out / f"{r.protocol}__{r.profile}__{name}.csv", index=False)

    backend = make_llm(profile=profiles[0], seed=seed)
    report = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "backend": {"name": getattr(backend, "name", "?"),
                    "model": getattr(backend, "model", "?")},
        "quick": quick, "seed": seed, "modes": list(modes),
        "profiles": profiles, "protocols": list(protocols), "with_mcq": with_mcq,
        "n_records": len(records),
        "wall_runtime_s": round(time.perf_counter() - started, 3),
        "metrics": {f"{r.protocol}/{r.profile}": r.as_dict() for r in records},
    }
    (out / "run_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    report["results_dir"] = str(out)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Run the Section 4.4 benchmarks and write results/.")
    parser.add_argument("--profiles", default=None,
                        help="comma-separated model profiles (default: every profiled model)")
    parser.add_argument("--protocols",
                        default="tool_use,critic_ablation,kg_eval")
    parser.add_argument("--quick", action="store_true",
                        help="small question sets, for a smoke run")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--no-mcq", action="store_true")
    args = parser.parse_args(argv)

    report = run_all(
        profiles=args.profiles.split(",") if args.profiles else None,
        quick=args.quick, seed=args.seed, out_dir=args.out,
        with_mcq=not args.no_mcq, protocols=tuple(args.protocols.split(",")),
    )
    print(f"{report['results_dir']}: {report['n_records']} records "
          f"({report['wall_runtime_s']} s wall) on the {report['backend']['name']} backend")
    for key, row in report["metrics"].items():
        pairs = [(k, v, row["reported"][k]) for k, v in row["reproduced"].items()
                 if k in row["reported"]]
        print(f"  {key}: " + (", ".join(
            f"{k} {v:.4f} vs {r:.4f} ({v - r:+.4f})" for k, v, r in pairs)
            or "no reported numbers for this model"))
    return 0


__all__ = ["RESULTS_DIR", "RunRecord", "main", "protocol_critic_ablation",
           "protocol_kg_eval", "protocol_tool_use", "run_all"]
