"""The eight-step MAKA loop of Figure 1, and the audit trail it leaves behind.

1. user -> CA                query ``q_t``
2. CA -> AA or KGA           routed instruction ``q̃_t`` (Equation 1)
3. AA tool execution / KGA retrieval   ``z_k = T_{j_k}(x_k)``, ``c_t = R_K(q̃_t, G_t)``
4. AA -> CA structured result; KGA -> CA evidence-linked context   ``y_t^A``, ``c_t``
5. CA integrates KGA context into the AA's reasoning
6. CA -> CRA integrated candidate answer
7. CRA -> CA review feedback ``d_t`` (Equation 2)
8. CA -> user final answer

Step 7 may send the loop back to step 2 with a revised instruction, bounded by the critique
budget ``L``; exhausting it escalates to the human, which is the human-in-the-loop handoff
the architecture is built around.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from .agents.analysis import AnalysisAgent, AnalysisResult
from .agents.central import CentralAgent, RouterDecision, integrate_knowledge, needs_evidence
from .agents.critic import CriticAgent, Critique
from .agents.knowledge import EvidenceContext, KnowledgeGraphAgent
from .config import get_config
from .constants import DECISION_ACCEPT, DECISION_ESCALATE
from .llm.base import LLMBackend, as_messages, msg, render_task
from .planning import Plan
from .provenance import ProvenanceMap
from .state import AuditEntry, ResourceRef, State

_SYNTHESIS_SYSTEM = (
    "You are the central agent composing the final answer. Report only quantities that "
    "appear in the tool outputs you were given, and cite the retrieved triples for any "
    "statement that comes from the knowledge graph."
)

_SYNTHESIS_USER = """User query: {query}

Tool outputs y_t^A (name = value):
{outputs}

Evidence-linked context c_t:
{evidence}

Reply with JSON: {{"answer": "<the answer>", "cited_outputs": [...],
                   "missing_outputs": [...], "ungrounded_claims": [...],
                   "literature_claims": [...]}}
"""


@dataclass
class LoopResult:
    query: str
    answer: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    route: RouterDecision | None = None
    analysis: AnalysisResult | None = None
    evidence: EvidenceContext | None = None
    critiques: list[Critique] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    audit: list[AuditEntry] = field(default_factory=list)
    turns: int = 0
    escalated: bool = False
    critic_enabled: bool = True
    mode: str = "maka"
    runtime_s: float = 0.0
    provenance: ProvenanceMap = field(default_factory=ProvenanceMap)

    @property
    def decision(self) -> str:
        return self.decisions[-1] if self.decisions else DECISION_ACCEPT

    @property
    def final(self) -> str:
        return DECISION_ESCALATE if self.escalated else self.decision

    @property
    def n_revise(self) -> int:
        return sum(1 for d in self.decisions if d == "revise")

    @property
    def passed(self) -> bool:
        """A trial passes when the loop accepted a fully grounded, fully executed answer."""
        if self.decision != DECISION_ACCEPT:
            return False
        if self.analysis is None and self.evidence is None:
            return False
        if self.analysis is not None and not self.analysis.ok:
            return False
        if self.payload.get("missing_outputs") or self.payload.get("ungrounded_claims"):
            return False
        return True

    @property
    def tool_precision(self) -> float:
        cited = self.payload.get("cited_outputs", [])
        if not cited:
            return 0.0
        return sum(1 for c in cited if c not in self.payload.get("ungrounded_claims", [])) / len(cited)

    @property
    def tool_recall(self) -> float:
        required = self.payload.get("required_outputs", [])
        if not required:
            return 1.0
        cited = set(self.payload.get("cited_outputs", []))
        return len(cited & set(required)) / len(required)

    @property
    def f1(self) -> float:
        p, r = self.tool_precision, self.tool_recall
        return 0.0 if p + r == 0 else 2 * p * r / (p + r)

    def trace(self) -> list[dict[str, Any]]:
        return [
            {"turn": e.turn, "actor": e.actor, "event": e.event, "detail": e.detail}
            for e in self.audit
        ]

    def as_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "answer": self.answer,
            "decision": self.decision,
            "escalated": self.escalated,
            "turns": self.turns,
            "n_revise": self.n_revise,
            "critic_enabled": self.critic_enabled,
            "mode": self.mode,
            "passed": self.passed,
            "f1": round(self.f1, 6),
            "route": self.route.as_dict() if self.route else None,
            "analysis": self.analysis.as_dict() if self.analysis else None,
            "evidence": self.evidence.as_dict() if self.evidence else None,
            "critiques": [c.as_dict() for c in self.critiques],
            "runtime_s": round(self.runtime_s, 4),
        }


class Orchestrator:
    """Runs one query through the four-agent loop."""

    def __init__(
        self,
        llm: LLMBackend,
        registry,
        ctx,
        *,
        knowledge_graph=None,
        config: dict[str, Any] | None = None,
        enable_critic: bool = True,
        mode: str = "maka",
        max_turns: int | None = None,
    ) -> None:
        cfg = config or get_config()
        self.llm = llm
        self.registry = registry
        self.ctx = ctx
        self.config = cfg
        self.enable_critic = enable_critic
        self.mode = mode
        self.max_turns = int(max_turns or cfg["orchestration"]["max_turns"])

        self.central = CentralAgent(llm, cfg)
        self.analysis = AnalysisAgent(llm, registry, ctx, cfg)
        self.knowledge = KnowledgeGraphAgent(llm, registry, ctx, knowledge_graph, cfg)
        self.critic = CriticAgent(llm, cfg)

    # --- the loop --------------------------------------------------------------------
    def ask(self, query: str, *, plan: Plan | None = None,
            injected_calls: list[list[Any]] | None = None,
            **selection: Any) -> LoopResult:
        started = time.perf_counter()
        state = State()
        result = LoopResult(query=query, critic_enabled=self.enable_critic, mode=self.mode)

        # u_C sees the loaded resources: routing is evaluated on s_t^p, not on an empty state
        if self.ctx.dataset is not None:
            state.load(ResourceRef(
                kind="dataset",
                identifier=self.ctx.extras.get("dataset_name", "inspection_pairs.csv"),
                payload=self.ctx.dataset,
                meta={"n_parts": len(self.ctx.dataset.parts),
                      "n_pair_keys": len(self.ctx.dataset.pair_keys)},
            ))
        if self.ctx.knowledge_graph is not None:
            state.load(ResourceRef(
                kind="summary", identifier="machining_kg",
                payload=self.ctx.knowledge_graph,
                meta=self.ctx.knowledge_graph.stats(),
            ))

        instruction = query
        for turn in range(self.max_turns):
            state.turn = turn
            # (1) (2) routing on the preprocessed state
            route = self.central.route(query if turn == 0 else instruction, state)
            result.route = route
            state.log("central", f"route.{route.agent_id}", source=route.source,
                      tool_categories=route.tool_categories,
                      validation_errors=route.validation_errors)

            # (3) (4) downstream agents
            gold_plan = plan or _plan_for(route, state, query, **selection)
            evidence: EvidenceContext | None = None
            analysis: AnalysisResult | None = None
            if needs_evidence(route) or route.routes_to_kg:
                evidence = self.knowledge.retrieve(
                    route.instruction, state, query=selection.get("retrieval_query")
                )
                result.evidence = evidence
            if not route.routes_to_kg:
                # on a revise round the candidate the CRA just rejected is handed back, so
                # the AA repairs the flagged calls rather than re-drawing the whole chain.
                # there is no candidate when the rejected turn went to the KGA instead.
                prior = (result.analysis.raw_calls if turn and result.analysis else None)
                analysis = self.analysis.run(
                    route.instruction, state, mode=self.mode, attempt=turn,
                    plan=gold_plan,
                    injected_calls=injected_calls if turn == 0 else None,
                    prior_calls=prior,
                )
                result.analysis = analysis

            # (5) integrate the graph context into what the CA is about to answer
            integrated = integrate_knowledge(
                route, route.instruction, evidence.claims if evidence else []
            )

            # (6) candidate answer
            payload = self._synthesize(query, integrated, analysis, evidence, state, turn)
            result.payload = {**payload, "required_outputs":
                              list(analysis.plan.required_outputs) if analysis else []}
            result.answer = payload.get("answer", "")

            if not self.enable_critic:
                result.decisions.append(DECISION_ACCEPT)
                break

            # (7) review
            critique = self.critic.review(query, payload, analysis, evidence, state)
            result.critiques.append(critique)
            result.decisions.append(critique.decision)

            if critique.decision == DECISION_ACCEPT:
                break
            if critique.decision == DECISION_ESCALATE:
                result.escalated = True
                break
            instruction = critique.next_instruction or _retry_instruction(route, critique)
            result.turns = turn + 1

        # (8) final answer
        result.turns += 1
        result.audit = state.audit
        result.provenance = state.provenance
        result.runtime_s = time.perf_counter() - started
        return result

    def _synthesize(self, query: str, instruction: str, analysis, evidence,
                    state: State, attempt: int) -> dict[str, Any]:
        # everything the tools produced is citable, including the retrieval identifiers
        outputs: dict[str, Any] = dict(analysis.outputs) if analysis else {}
        if evidence:
            outputs["evidence_ids"] = evidence.evidence_ids
            outputs["claims"] = evidence.claims
        required = list(analysis.plan.required_outputs) if analysis else ["evidence_ids"]
        task = {
            "kind": "answer",
            "question": query,
            "required_outputs": required,
            "computed": outputs,
            "evidence_ids": evidence.evidence_ids if evidence else [],
            "claims": evidence.claims if evidence else [],
            "attempt": attempt,
        }
        response = self.llm.complete(as_messages([
            msg("system", _SYNTHESIS_SYSTEM),
            msg("user", _SYNTHESIS_USER.format(
                query=query,
                outputs=_short(outputs, required),
                evidence=_short({"evidence_ids": evidence.evidence_ids,
                                 "claims": evidence.claims}, []) if evidence else "(none)",
            ) + render_task(task)),
        ]))
        body = response.json()
        return {
            "answer": body.get("answer", ""),
            "cited_outputs": list(body.get("cited_outputs", [])),
            "missing_outputs": list(body.get("missing_outputs", [])),
            "ungrounded_claims": list(body.get("ungrounded_claims", [])),
            "literature_claims": list(body.get("literature_claims", [])),
            # c_t as retrieved, and separately what the answer actually cited out of it
            "evidence_ids": evidence.evidence_ids if evidence else [],
            "cited_evidence_ids": list(body.get("cited_evidence_ids", [])),
        }


def _plan_for(route: RouterDecision, state: State, query: str, *,
              intent: str | None = None, **selection: Any):
    """Build the plan the AA is expected to reproduce.

    Intent is classified from the user's own words, not from the routed instruction: the
    CA rewrites the instruction with verbs of its own ("Compute ... compensation values"),
    and the retry instruction carries the critic's complaint, so either one would pull
    every query onto the L3 compensation plan.
    """
    from .planning import build_plan

    known = {k: v for k, v in selection.items() if v not in (None, [], ())}
    if "retrieval_query" in known:
        known["query"] = known.pop("retrieval_query")
    if route.references.get("pair_keys") and "pair_keys" not in known:
        known["pair_keys"] = route.references["pair_keys"]
    if route.references.get("part_indices") and "parts" not in known:
        known["parts"] = route.references["part_indices"]
    return build_plan(query, intent=intent, **known)


def _retry_instruction(route: RouterDecision, critique: Critique) -> str:
    issues = "; ".join(critique.issues[:3])
    return (f"{route.instruction}\nPrevious attempt was rejected by the critic agent: {issues}. "
            f"Re-select the tool-call sequence so every reported number traces to a tool "
            f"output and every bound is respected.")


def _short(values: dict[str, Any], preferred: list[str], limit: int = 8) -> str:
    keys = [k for k in preferred if k in values] + [k for k in values if k not in preferred]
    lines = []
    for key in keys[:limit]:
        lines.append(f"{key} = {_fmt(values[key])}")
    return "\n".join(lines) if lines else "(none)"


def _fmt(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        head = ", ".join(_fmt(v) for v in list(value)[:3])
        return f"[{head}{', ...' if len(value) > 3 else ''}]"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)
