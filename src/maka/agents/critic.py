"""Critic agent -- Section 3.4, Equation (2).

    (d_t, a_{t+1}, q̃_{t+1}, s_t^+) = pi_R(q_t, y_t, s_t),   d_t in {accept, revise, escalate}

"The CRA evaluates candidate outputs along four classes of checks: (i) intent alignment
with the user query; (ii) tool-grounding completeness, requiring every numeric quantity to
map to an AA tool output identifier; (iii) evidence grounding, requiring any literature or
constraint claim to cite retrieved triples from ``c_t``; and (iv) safety and validity bounds
on compensation vectors (bounded magnitudes, nonnegative variability proxies)."

The four checks themselves are implemented as deterministic predicates over
``y_t = (y_t^A, c_t)`` -- they are exactly checkable from the provenance map -- and the
language model is asked to turn them into a decision.  The critique budget ``L`` bounds how
many ``revise`` rounds one query may consume before the query is escalated to the human.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from ..constants import DECISION_ACCEPT, DECISION_ESCALATE, DECISION_REVISE
from ..llm.base import LLMBackend, as_messages, msg, render_task
from ..state import State

_SYSTEM = (
    "You are the critic agent of MAKA. You audit a candidate answer against the four check "
    "classes and decide accept, revise or escalate. You do not rewrite the answer."
)

_USER = """User query: {query}

Candidate answer:
{candidate}

Rule-level findings from the four checks:
{findings}

Critique invocations already spent this query: {n_revise} of budget L={budget}

Reply with JSON: {{"decision": "accept"|"revise"|"escalate",
                   "issues": ["..."], "next_instruction": "<what the AA must do differently>"}}
"""


@dataclass
class Critique:
    decision: str
    issues: list[str]
    next_instruction: str = ""
    n_revise: int = 0
    findings: list[str] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return self.decision == DECISION_ACCEPT

    @property
    def escalated(self) -> bool:
        return self.decision == DECISION_ESCALATE

    def as_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "issues": self.issues,
            "next_instruction": self.next_instruction,
            "n_revise": self.n_revise,
            "rule_findings": self.findings,
        }


class CriticAgent:
    def __init__(self, llm: LLMBackend, config: dict[str, Any] | None = None) -> None:
        self.llm = llm
        cfg = (config or {})
        self.budget_L = int(cfg.get("critique_budget_L", 4))
        self.safety = dict(cfg.get("safety", {}))

    # --- the four check classes -----------------------------------------------------
    def findings(self, query: str, answer: Mapping[str, Any],
                 analysis: Any, evidence: Any) -> list[str]:
        """Rule-level violations, computed without any model call."""
        issues: list[str] = []
        issues += self._check_intent(query, analysis)
        issues += self._check_execution(analysis)
        issues += self._check_tool_grounding(answer, analysis)
        issues += self._check_evidence_grounding(answer, evidence)
        issues += self._check_safety(analysis)
        return issues

    def _check_execution(self, analysis: Any) -> list[str]:
        """A failed or unbound tool step can never be presented as a grounded answer."""
        if analysis is None:
            return []
        issues: list[str] = []
        failed = getattr(analysis, "failed_steps", None) or []
        if failed:
            details = ", ".join(
                f"{step.tool}: {step.error or 'failed'}" for step in failed[:3]
            )
            issues.append("tool grounding: tool execution failed: " + details)
        binding_errors = getattr(analysis, "binding_errors", None) or []
        if binding_errors:
            issues.append("tool grounding: argument binding failed: "
                          + "; ".join(str(error) for error in binding_errors[:3]))
        return issues

    def _check_intent(self, query: str, analysis: Any) -> list[str]:
        if analysis is None:
            return []
        requested = _requested_pairs(query)
        used = set(analysis.outputs.get("pair_keys") or [])
        if not used:
            # nothing in the plan was selection-bearing, so there is no selection to check
            return []
        missing = [k for k in requested if k not in used]
        if missing:
            return [f"intent alignment: the answer covers {sorted(used)} but the query "
                    f"asked about {missing}"]
        return []

    def _check_tool_grounding(self, answer: Mapping[str, Any], analysis: Any) -> list[str]:
        if not self.safety.get("require_provenance_for_numbers", True):
            return []
        ungrounded = list(answer.get("ungrounded_claims", []))
        missing = list(answer.get("missing_outputs", []))
        issues: list[str] = []
        if ungrounded:
            issues.append("tool grounding: " + ", ".join(ungrounded)
                          + " appear in the answer with no AA tool output identifier")
        if missing:
            issues.append("tool grounding: required outputs " + ", ".join(missing)
                          + " were computed but never reported")
        return issues

    def _check_evidence_grounding(self, answer: Mapping[str, Any], evidence: Any) -> list[str]:
        claims = list(answer.get("literature_claims", []))
        if not claims:
            return []
        cited = list(answer.get("cited_evidence_ids", []))
        if not cited:
            return [f"evidence grounding: the answer asserts {len(claims)} sentences from G_t "
                    "without citing a single retrieved triple of c_t"]
        available = set(getattr(evidence, "evidence_ids", []) or [])
        outside = [i for i in cited if i not in available]
        if outside:
            return [f"evidence grounding: triples {outside[:3]} are cited but are not in c_t"]
        return []

    def _check_safety(self, analysis: Any) -> list[str]:
        if analysis is None:
            return []
        out = analysis.outputs
        issues: list[str] = []
        max_r = float(self.safety.get("max_radius_offset_in", 0.005))
        max_l = float(self.safety.get("max_length_offset_in", 0.01))
        for key, bound, label in (("Trc_in", max_r, "radius"), ("Tlc_in", max_l, "length")):
            values = [abs(float(v)) for v in out.get(key, []) if isinstance(v, (int, float))]
            over = [v for v in values if v > bound]
            if over:
                issues.append(f"safety bounds: {label} offset {max(over):.6f} in exceeds the "
                              f"{bound:.4f} in shop-floor limit")
        if out.get("bounded_keys"):
            issues.append("safety bounds: offsets were clipped for "
                          + ", ".join(map(str, out["bounded_keys"])))
        fractions = [float(f) for f in out.get("phi_drift", []) if isinstance(f, (int, float))]
        limit = float(self.safety.get("max_drift_fraction", 0.75))
        if fractions and max(fractions) > limit:
            issues.append(f"safety bounds: drift explains {max(fractions):.2f} of the "
                          f"deviation, above the {limit:.2f} review threshold")
        proxies = [float(p) for p in out.get("psi_variability", [])
                   if isinstance(p, (int, float))]
        proxy_limit = float(self.safety.get("max_variability_proxy", 1.0))
        if proxies and max(proxies) > proxy_limit:
            issues.append(f"validity bounds: variability proxy psi_k^w = {max(proxies):.3f} "
                          f"exceeds {proxy_limit}, so the attribution is low confidence")
        return issues

    # --- pi_R ------------------------------------------------------------------------
    def review(self, query: str, answer: Mapping[str, Any], analysis: Any, evidence: Any,
               state: State) -> Critique:
        findings = self.findings(query, answer, analysis, evidence)
        n_revise = state.critique_invocations
        task = {
            "kind": "critique",
            "candidate_degraded": bool(findings),
            "detected_issues": findings,
            "n_revise": n_revise,
            "critique_budget_L": self.budget_L,
        }
        response = self.llm.complete(as_messages([
            msg("system", _SYSTEM),
            msg("user", _USER.format(
                query=query,
                candidate=_clip(str(answer.get("answer", answer))),
                findings="\n".join(f"- {f}" for f in findings) or "- none",
                n_revise=n_revise, budget=self.budget_L,
            ) + render_task(task)),
        ]))
        body = response.json()
        decision = str(body.get("decision", DECISION_ACCEPT))
        if decision not in (DECISION_ACCEPT, DECISION_REVISE, DECISION_ESCALATE):
            decision = DECISION_ESCALATE if findings else DECISION_ACCEPT

        # Hard safety gates: a failed tool step must never be accepted; revision is
        # bounded by L for both tracks, not only by the simulated backend's policy.
        analysis_failed = bool(
            analysis is not None
            and ((getattr(analysis, "failed_steps", None) or [])
                 or (getattr(analysis, "binding_errors", None) or []))
        )
        if analysis_failed and decision == DECISION_ACCEPT:
            decision = (DECISION_ESCALATE if n_revise >= self.budget_L
                        else DECISION_REVISE)
        if decision == DECISION_REVISE and n_revise >= self.budget_L:
            decision = DECISION_ESCALATE

        state.critique_invocations = n_revise + (1 if decision == DECISION_REVISE else 0)
        state.log("critic", f"decision.{decision}", n_issues=len(findings),
                  budget_remaining=max(0, self.budget_L - state.critique_invocations))
        return Critique(
            decision=decision,
            issues=[str(i) for i in body.get("issues", findings)],
            next_instruction=str(body.get("next_instruction", "")),
            n_revise=state.critique_invocations,
            findings=findings,
        )


def _clip(text: str, limit: int = 600) -> str:
    return text if len(text) <= limit else text[:limit] + " ..."


_PAIR_RE = re.compile(r"(?<!\d)(\d{1,2})\+(\d{1,3})(?!\d)")


def _requested_pairs(query: str) -> list[str]:
    return [f"{a}+{b}" for a, b in _PAIR_RE.findall(query)]
