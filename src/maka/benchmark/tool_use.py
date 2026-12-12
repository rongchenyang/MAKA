"""Protocol 1 -- tool-use pass rates at three levels (Section 4.4.1).

"We define three levels of tool-use complexity ... L1 requires a single tool call, L2
requires two calls ... L3 requires three or more calls with strict dependency ordering."
Each level is run twice: once with the model answering in one shot, once inside the MAKA
loop, which is the paper's own paired comparison.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import pandas as pd

from ..runtime import build_orchestrator
from ..planning import build_plan
from .questions import LEVELS, Question, tool_use_questions
from .scoring import Grade, grade


@dataclass
class Trial:
    qid: str
    level: str
    intent: str
    mode: str
    profile: str
    grade: Grade
    decision: str
    turns: int
    escalated: bool
    runtime_s: float
    text: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"qid": self.qid, "level": self.level, "intent": self.intent,
                "mode": self.mode, "profile": self.profile, "decision": self.decision,
                "turns": self.turns, "escalated": self.escalated,
                "runtime_s": round(self.runtime_s, 4), "text": self.text,
                **self.grade.as_dict()}


@dataclass
class ToolUseResult:
    profile: str
    trials: list[Trial] = field(default_factory=list)

    def table(self) -> pd.DataFrame:
        rows = []
        for level in LEVELS:
            for mode in self.modes():
                sel = [t for t in self.trials if t.level == level and t.mode == mode]
                if not sel:
                    continue
                rows.append({
                    "level": level, "mode": mode, "n": len(sel),
                    "pass_rate_pct": 100.0 * sum(t.grade.passed for t in sel) / len(sel),
                    "mean_tool_f1": sum(t.grade.f1 for t in sel) / len(sel),
                    "mean_recall": sum(t.grade.recall for t in sel) / len(sel),
                    "escalations": sum(t.escalated for t in sel),
                    "mean_turns": sum(t.turns for t in sel) / len(sel),
                    "mean_runtime_s": sum(t.runtime_s for t in sel) / len(sel),
                })
        return pd.DataFrame(rows)

    def uplift(self) -> pd.DataFrame:
        """The paper's "uplift" column: MAKA-assisted minus single-shot pass rate."""
        tab = self.table().set_index(["level", "mode"])["pass_rate_pct"]
        rows = []
        for level in LEVELS:
            single = tab.get((level, "single_shot"))
            maka = tab.get((level, "maka"))
            if single is None or maka is None:
                continue
            rows.append({"level": level, "single": single, "maka": maka, "uplift": maka - single})
        return pd.DataFrame(rows)

    def modes(self) -> list[str]:
        seen: list[str] = []
        for t in self.trials:
            if t.mode not in seen:
                seen.append(t.mode)
        return seen

    def as_dict(self) -> dict[str, Any]:
        return {"protocol": "tool_use", "profile": self.profile,
                "n_trials": len(self.trials),
                "summary": self.table().to_dict(orient="records"),
                "uplift": self.uplift().to_dict(orient="records")}

    def trials_frame(self) -> pd.DataFrame:
        return pd.DataFrame([t.as_dict() for t in self.trials])


def run_tool_use(
    profile: str,
    questions: Sequence[Question] | None = None,
    *,
    modes: Sequence[str] = ("single_shot", "maka"),
    enable_critic: bool = True,
    seed: int | None = None,
    with_kg: bool = True,
    config: dict[str, Any] | None = None,
) -> ToolUseResult:
    questions = list(questions if questions is not None else tool_use_questions())
    out = ToolUseResult(profile=profile)
    for mode in modes:
        # the baseline is the model alone: one attempt, no critic, no re-issued instruction
        solo = mode == "single_shot"
        rt = build_orchestrator(profile=profile, mode=mode,
                                enable_critic=enable_critic and not solo,
                                max_turns=1 if solo else None,
                                seed=seed, with_kg=with_kg, config=config)
        for q in questions:
            plan = build_plan(q.text, intent=q.intent, **q.selection)
            result = rt.orchestrator.ask(q.text, plan=plan)
            out.trials.append(Trial(
                qid=q.qid, level=q.level, intent=q.intent, mode=mode, profile=profile,
                grade=grade(result, plan), decision=result.decision, turns=result.turns,
                escalated=result.escalated, runtime_s=result.runtime_s, text=q.text,
            ))
    return out
