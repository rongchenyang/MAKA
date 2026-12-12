"""Grading of one loop run against the gold plan (Section 4.4.1/4.4.2).

Section 4.4.1 passes a trial when the agent produced "the complete, correctly ordered tool
sequence"; Section 4.4.2 scores the same sequence with precision/recall against the gold
tool set.  Both are computed here from :class:`maka.agents.analysis.AnalysisResult` alone,
so the score never depends on what the critic decided.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

from ..planning import Plan


@dataclass
class Grade:
    passed: bool
    recall: float                    # fraction of gold tools that ran
    precision: float                 # fraction of emitted tools that are gold
    f1: float
    n_calls: int
    n_gold: int
    executed_ok: bool
    grounded: bool                   # every reported number traces to a tool output
    missing_outputs: list[str] = field(default_factory=list)
    off_gold_tools: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed, "recall": round(self.recall, 6),
            "precision": round(self.precision, 6), "f1": round(self.f1, 6),
            "n_calls": self.n_calls, "n_gold": self.n_gold,
            "executed_ok": self.executed_ok, "grounded": self.grounded,
            "missing_outputs": list(self.missing_outputs),
            "off_gold_tools": list(self.off_gold_tools),
            "reasons": list(self.reasons),
        }


def _names(calls: Sequence[Any]) -> list[str]:
    out = []
    for call in calls:
        if isinstance(call, dict):
            out.append(str(call.get("tool", "")))
        elif call:
            out.append(str(call[0]))
    return out


def prf(gold: Sequence[str], emitted: Sequence[str]) -> tuple[float, float, float]:
    """Precision / recall / F1 of a bag of tool identifiers against the gold bag."""
    if not gold:
        return (1.0, 1.0, 1.0) if not emitted else (0.0, 1.0, 0.0)
    remaining = list(emitted)
    hit = 0
    for name in gold:
        if name in remaining:
            remaining.remove(name)
            hit += 1
    recall = hit / len(gold)
    precision = hit / len(emitted) if emitted else 0.0
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return precision, recall, f1


def grade(result: Any, plan: Plan | None = None) -> Grade:
    """Score a :class:`maka.orchestration.LoopResult` on its tool sequence and its grounding."""
    analysis = getattr(result, "analysis", None)
    evidence = getattr(result, "evidence", None)
    payload = getattr(result, "payload", {}) or {}
    gold = list(plan.tools()) if plan is not None else (
        list(analysis.plan.tools()) if analysis is not None else [])
    required = list(plan.required_outputs) if plan is not None else (
        list(analysis.plan.required_outputs) if analysis is not None else [])

    if analysis is None:                                  # pure knowledge route
        # the KGA ran R_K itself: one retrieval is one kg_retrieve call
        emitted = ["kg_retrieve"] if evidence is not None else []
        outputs = {"evidence_ids": list(getattr(evidence, "evidence_ids", []) or []),
                   "claims": list(getattr(evidence, "claims", []) or [])}
        executed_ok = bool(outputs["evidence_ids"])
    else:
        emitted = _names(analysis.raw_calls)
        outputs = analysis.outputs
        executed_ok = analysis.ok

    precision, recall, f1 = prf(gold, emitted)
    missing = [k for k in required if k not in outputs and k != "evidence_ids"]
    if required.count("evidence_ids") and not (evidence or "evidence_ids" in outputs):
        missing.append("evidence_ids")
    grounded = not payload.get("ungrounded_claims") and not missing

    reasons: list[str] = []
    if not executed_ok:
        reasons.append("tool sequence did not execute cleanly")
    if missing:
        reasons.append("required outputs missing: " + ", ".join(missing))
    if payload.get("ungrounded_claims"):
        reasons.append("ungrounded numbers in the answer")
    if recall < 1.0:
        reasons.append("gold tools not called")

    return Grade(
        passed=bool(executed_ok and grounded and recall >= 1.0),
        recall=recall, precision=precision, f1=f1,
        n_calls=len(emitted), n_gold=len(gold),
        executed_ok=executed_ok, grounded=grounded,
        missing_outputs=missing,
        off_gold_tools=[n for n in emitted if n not in gold],
        reasons=reasons,
    )


def degradation(candidate: Sequence[Any], gold: Sequence[str],
                 drop_probability: float, rng: Any,
                 alternatives: Sequence[str] = ()) -> tuple[list[Any], list[str]]:
    """Corrupt a gold sequence the way Section 4.4.2 describes it.

    "we generate a degraded candidate by dropping or corrupting one or more tool calls
    (drop probability 0.3)": the stated probability applies to each of the two operations --
    a call is dropped with probability 0.3 and, if it survives, re-labelled with a wrong
    identifier with probability 0.3 again, so a call is emitted unchanged only with
    probability ``(1 - p)^2``.  That reading is what makes the paper's own
    ``degraded_trials`` of 423/450 = 94% reachable; splitting 0.3 between the two operations
    leaves barely half the trials degraded at all.  Returns the degraded sequence and the
    identifiers that were tampered with, i.e. the ground truth the critic is scored against.
    """
    kept: list[Any] = []
    tampered: list[str] = []
    for call in candidate:
        name = _names([call])[0]
        if name not in gold:
            kept.append(call)
            continue
        if rng.random() < drop_probability:
            tampered.append(name)
            continue
        if rng.random() < drop_probability:
            pool = [t for t in (alternatives or gold) if t != name] or [name]
            tampered.append(name)
            args = call[1] if len(call) > 1 and call[1] else {}
            kept.append([rng.choice(pool), dict(args)])
            continue
        kept.append(call)
    return kept, tampered
