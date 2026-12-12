"""Central agent -- Section 3.1, the ``pi_C`` router of Equation (1).

"Let ``q_t`` be a natural language query, ``s_t`` an internal state, and ``pi_C`` the
routing policy. The CA first decides whether a query is directly answerable or whether it
requires downstream processing. For queries that require additional processing, the CA
generates a normalized instruction ``q̃_t``, selects an execution path, and routes the task
to either AA or KGA."

    (a_t, q̃_t, s_t^+) = pi_C(q_t, s_t)                                    (1)

with the preprocessing update ``s_t^p = u_C(q_t, s_t)`` evaluated before routing, a
JSON-schema validator on the emitted object, and the deterministic heuristic ``pi_D`` as
the fallback when validation fails.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ..constants import AGENT_ANALYSIS, AGENT_KNOWLEDGE
from ..llm.base import LLMBackend, as_messages, msg, render_task
from ..schema import ROUTER_JSON, deterministic_route, validate_router_output
from ..state import State

_SYSTEM = (
    "You are the central agent of MAKA. You do not answer the machining question yourself. "
    "You normalize it into an instruction, choose the downstream agent that must act, and "
    "state the condition under which your routing counts as valid. Reply with JSON only."
)

_USER = """Query: {query}

State summary (references to loaded resources, cached intermediates, invocation history):
{state}

Available tool categories: {categories}

Emit exactly this JSON object:
{contract}
"""


@dataclass
class RouterDecision:
    agent_id: str
    instruction: str
    references: dict[str, Any]
    tool_categories: list[str]
    condition: str
    source: str = "pi_C"
    validation_errors: list[str] = field(default_factory=list)
    latency_s: float = 0.0

    @property
    def routes_to_kg(self) -> bool:
        return self.agent_id == AGENT_KNOWLEDGE

    def as_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "instruction": self.instruction,
            "references": self.references,
            "tool_categories": list(self.tool_categories),
            "condition": self.condition,
            "source": self.source,
        }


class CentralAgent:
    def __init__(self, llm: LLMBackend, config: dict[str, Any] | None = None) -> None:
        self.llm = llm
        self.config = config or {}

    # --- u_C: preprocessing update ------------------------------------------------
    def preprocess(self, query: str, state: State) -> State:
        """Attach the resources the query refers to before routing is evaluated on them."""
        refs = _extract_references(query)
        for identifier, payload in refs.items():
            if not state.has_resource(identifier):
                state.log("central", "preprocess.attach", identifier=identifier, payload=payload)
        state.observations.setdefault("query", query)
        state.observations["requested"] = refs
        return state

    # --- pi_C: routing --------------------------------------------------------------
    def route(self, query: str, state: State) -> RouterDecision:
        preprocessed = self.preprocess(query, state)
        payload = {
            "kind": "route",
            "query": query,
            "state_summary": preprocessed.summary(),
        }
        response = self.llm.complete(as_messages([
            msg("system", _SYSTEM),
            msg("user", _USER.format(
                query=query,
                state=_fmt(preprocessed.summary()),
                categories=", ".join(self.config.get("tool_categories", [])),
                contract=ROUTER_JSON,
            ) + render_task(payload)),
        ]))

        try:
            candidate = response.json()
        except ValueError as exc:
            candidate = {}
            errors = [f"unparseable router output: {exc}"]
            return self._fallback(query, preprocessed, errors)

        result = validate_router_output(candidate)
        if result.ok:
            return RouterDecision(
                agent_id=candidate["agent_id"],
                instruction=candidate["instruction"],
                references=candidate["references"],
                tool_categories=list(candidate["tool_categories"]),
                condition=candidate.get("condition", ""),
                source="pi_C",
                latency_s=response.latency_s,
            )
        return self._fallback(query, preprocessed, result.errors)

    def _fallback(self, query: str, state: State, errors: list[str]) -> RouterDecision:
        """``pi_D``: keyword/resource heuristic, guaranteed to satisfy the schema."""
        obj = deterministic_route(query, state.summary())
        state.log("central", "route.fallback.pi_D", errors=errors)
        return RouterDecision(
            agent_id=obj["agent_id"],
            instruction=obj["instruction"],
            references=obj["references"],
            tool_categories=list(obj["tool_categories"]),
            condition=obj["condition"],
            source="pi_D",
            validation_errors=errors,
        )


_SELECTION_RE = re.compile(r"(?<!\d)(\d{1,2})\+(\d{1,3})(?!\d)")
_RANGE_RE = re.compile(r"parts?\s+(\d{1,2})\s*(?:-|to|through)\s*(\d{1,2})", re.I)
_NUMBER_RE = re.compile(r"\bpart\s*(\d{1,2})\b", re.I)


def _extract_references(query: str) -> dict[str, Any]:
    """Resolve the files / part indices / pair keys a query mentions into state references."""
    refs: dict[str, Any] = {"pair_keys": [], "part_indices": []}
    refs["pair_keys"] = [f"{a}+{b}" for a, b in _SELECTION_RE.findall(query)]
    for a, b in _RANGE_RE.findall(query):
        refs["part_indices"] = list(range(int(a), int(b) + 1))
    for n in _NUMBER_RE.findall(query):
        if int(n) not in refs["part_indices"]:
            refs["part_indices"].append(int(n))
    return {k: v for k, v in refs.items() if v}


def _fmt(value: Any) -> str:
    import json
    return json.dumps(value, default=str, sort_keys=True, ensure_ascii=False)


def integrate_knowledge(decision: RouterDecision, analysis_instruction: str,
                        evidence: list[str]) -> str:
    """Step 5 of Figure 1: fold the KGA context into the instruction the AA works from."""
    if not evidence:
        return analysis_instruction
    joined = "; ".join(evidence[:3])
    return f"{analysis_instruction}\nContext from G_t: {joined}"


def needs_evidence(decision: RouterDecision) -> bool:
    """Whether the routed path asks the KGA for grounding alongside the AA."""
    return ("knowledge_retrieval" in decision.tool_categories
            or decision.agent_id == AGENT_KNOWLEDGE)
