"""Protocol 2 -- paired critic ablation (Section 4.4.2).

"For each query we generate a degraded candidate by dropping or corrupting one or more tool
calls (drop probability 0.3) and let the CRA review it, paired with the same candidate
reviewed without the critic."

Each trial therefore runs twice over the *same* degraded sequence ``tau'``:

``without critic``  the candidate is accepted as it stands, and the tool sequence is scored
                    against the gold sequence;
``with critic``     the four checks of Section 3.4 run, a flagged candidate is re-issued to
                    the AA, and the repaired sequence is scored instead.

Both arms score the calls that actually *executed*: a step whose ``$from`` binding never
resolved produced no output, and Section 4.4.1 passes on "the complete, correctly ordered
tool sequence", not on a list of identifiers that were written down.

Both the tool-sequence F1 (the paper's ``critic_f1``) and the CRA's own flagging F1 as a
detector are reported, because the two numbers answer different questions.

Only questions whose gold sequence the AA executes enter the trial set: the degradation is a
property of a tool-call sequence, and a question the KGA answers with a single ``R_K`` call
gives the critic nothing to audit.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Sequence

import pandas as pd

from ..constants import ALL_TOOLS, DEFAULT_DROP_PROBABILITY, KG_PATH_TOOLS
from ..planning import build_plan
from ..runtime import build_orchestrator
from ..state import State
from .questions import Question, tool_use_questions
from .scoring import degradation, prf


def _aa_executes(question: Question) -> bool:
    """Whether the AA, not the KGA, runs this question's gold sequence.

    Section 4.4.2 degrades a *tool-call sequence* and asks the CRA to audit it.  A question
    the KGA answers with one ``R_K`` call has no sequence for the AA to corrupt, so its trial
    would score a degradation the critic is never shown -- and never sees.
    """
    return bool(set(question.plan().tools()) - KG_PATH_TOOLS)


@dataclass
class AblationTrial:
    qid: str
    level: str
    profile: str
    degraded: bool
    dropped: list[str]
    f1_without: float
    f1_with: float
    flagged: bool                  # what the CRA decided
    should_flag: bool              # ground truth: the candidate really was degraded
    improved_tools: bool
    reduced_missing: bool
    full_recovery: bool
    turns: int
    decision: str

    def as_dict(self) -> dict[str, Any]:
        return {"qid": self.qid, "level": self.level, "profile": self.profile,
                "degraded": self.degraded, "dropped": list(self.dropped),
                "f1_without": round(self.f1_without, 6), "f1_with": round(self.f1_with, 6),
                "flagged": self.flagged, "should_flag": self.should_flag,
                "improved_tools": self.improved_tools, "reduced_missing": self.reduced_missing,
                "full_recovery": self.full_recovery, "turns": self.turns,
                "decision": self.decision}


@dataclass
class AblationResult:
    profile: str
    drop_probability: float
    trials: list[AblationTrial] = field(default_factory=list)

    @property
    def n_trials(self) -> int:
        return len(self.trials)

    @property
    def n_degraded(self) -> int:
        return sum(1 for t in self.trials if t.degraded)

    def summary(self) -> dict[str, float]:
        """The Section 4.4.2 columns, all averaged over the paired trials."""
        deg = [t for t in self.trials if t.degraded]
        clean = [t for t in self.trials if not t.degraded]
        tp = sum(t.flagged and t.should_flag for t in deg)
        fp = sum(t.flagged and not t.should_flag for t in clean)
        fn = len(deg) - tp
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        flag_f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
        return {
            "n_trials": float(self.n_trials),
            "n_degraded": float(self.n_degraded),
            "critic_f1_without_critic": sum(t.f1_without for t in self.trials) / max(1, self.n_trials),
            "critic_f1_with_critic": sum(t.f1_with for t in self.trials) / max(1, self.n_trials),
            "critic_f1_gain": (sum(t.f1_with for t in self.trials)
                               - sum(t.f1_without for t in self.trials)) / max(1, self.n_trials),
            "flag_precision": precision,
            "flag_recall": recall,
            "flag_f1": flag_f1,
            "improved_tools_pct": 100.0 * sum(t.improved_tools for t in deg) / len(deg) if deg else 0.0,
            "reduced_missing_pct": 100.0 * sum(t.reduced_missing for t in deg) / len(deg) if deg else 0.0,
            "full_recovery_pct": 100.0 * sum(t.full_recovery for t in deg) / len(deg) if deg else 0.0,
        }

    def as_dict(self) -> dict[str, Any]:
        return {"protocol": "critic_ablation", "profile": self.profile,
                "drop_probability": self.drop_probability,
                "summary": {k: round(v, 6) for k, v in self.summary().items()},
                "trials": [t.as_dict() for t in self.trials]}

    def trials_frame(self) -> pd.DataFrame:
        return pd.DataFrame([t.as_dict() for t in self.trials])


def run_critic_ablation(
    profile: str,
    questions: Sequence[Question] | None = None,
    *,
    drop_probability: float = DEFAULT_DROP_PROBABILITY,
    seed: int | None = None,
    config: dict[str, Any] | None = None,
) -> AblationResult:
    """Paired ablation over one model profile; call per profile to reach 6 x 75 = 450 trials.

    The same degraded sequence is executed twice: once by a loop with the CRA switched off,
    once by the full eight-step loop, so the paired difference is the critic alone.

    Only the questions whose gold sequence the AA executes are kept (see
    :func:`_aa_executes`), and the survivors are cycled back up to the requested count, so
    every trial still carries a sequence the CRA can actually audit.
    """
    pool = [q for q in (list(questions) if questions is not None else tool_use_questions())
            if _aa_executes(q)]
    if not pool:
        raise ValueError("no question in this set has an AA-executed tool sequence")
    n_requested = len(list(questions)) if questions is not None else 75
    questions = [pool[i % len(pool)] for i in range(n_requested)]
    off = build_orchestrator(profile=profile, enable_critic=False, seed=seed, config=config)
    on = build_orchestrator(profile=profile, enable_critic=True, seed=seed, config=config)

    out = AblationResult(profile=profile, drop_probability=drop_probability)
    for q in questions:
        plan = build_plan(q.text, intent=q.intent, **q.selection)
        gold = plan.as_list()
        rng = random.Random(f"{seed or 0}|ablation|{q.qid}|{profile}")

        degraded, dropped = degradation(gold, plan.tools(), drop_probability, rng, ALL_TOOLS)
        is_degraded = bool(dropped)

        # (a) the candidate as emitted, reviewed by nothing
        plain = off.orchestrator.analysis.execute(degraded, plan, State())
        ran = [s.tool for s in plain.steps if s.ok]
        f1_without = prf(plan.tools(), ran)[2]

        # (b) the identical candidate inside the loop with the CRA switched on
        reviewed = on.orchestrator.ask(q.text, plan=plan, injected_calls=degraded)
        steps = reviewed.analysis.steps if reviewed.analysis else []
        final = [s.tool for s in steps if s.ok] if steps else ran
        f1_with = prf(plan.tools(), final)[2]

        gold_missing = len(set(plan.tools()) - set(ran))
        final_missing = len(set(plan.tools()) - set(final))
        flagged = any(d != "accept" for d in reviewed.decisions)
        out.trials.append(AblationTrial(
            qid=q.qid, level=q.level, profile=profile, degraded=is_degraded, dropped=dropped,
            f1_without=f1_without, f1_with=f1_with,
            flagged=flagged, should_flag=is_degraded,
            improved_tools=f1_with > f1_without,
            reduced_missing=final_missing < gold_missing,
            full_recovery=abs(f1_with - 1.0) < 1e-9,
            turns=reviewed.turns, decision=reviewed.decision,
        ))
    return out
