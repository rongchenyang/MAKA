"""Knowledge graph agent -- Section 3.3.

"KGA processes the normalized instruction ``q̃_t``, performs retrieval ``c_t = R_K(q̃_t, G_t)``
over a symbolic graph ``G_t = (V_t, E_t, R_t)``, and returns evidence-linked context to the
CA."  ``V_t``, ``E_t`` and ``R_t`` are the node set (entity mentions and numeric attributes),
the edge set (triples) and the relation typing function.

Retrieval scoring follows the paper's mixed lexical/contextual form

    s_i = cos(q_t, v_i) + lambda * cos(q_t, u_i)

with a pre-filter that keeps the ``p = min(N, max(m, ceil(alpha * N)))`` highest-scoring
candidate triples, an inclusion floor ``tau = mu + 2 sigma`` over the retained score
distribution, a bounded neighbourhood expansion of depth ``d_M`` and breadth ``b_M``, and a
top-``k_0`` fallback when the floor rejects everything.  All of it lives in
:meth:`maka.kg.graph.KnowledgeGraph.retrieve`; this module is the agent wrapper, the prompt
and the evidence bookkeeping.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..kg.graph import KnowledgeGraph, RetrievalResult
from ..llm.base import LLMBackend, as_messages, msg, render_task
from ..state import State

_SYSTEM = (
    "You are the knowledge-graph agent of MAKA. You answer only from triples retrieved from "
    "G_t and you cite the triple identifier for every claim you pass back."
)

_USER = """Normalised instruction:
{instruction}

Graph G_t = (V_t, E_t, R_t):
{graph}

Return the evidence-linked context for this instruction as JSON:
{{"claims": ["<sentence quoting a retrieved triple>", ...],
  "evidence_ids": [<triple_id>, ...]}}
"""


@dataclass
class EvidenceContext:
    """``c_t`` -- what the KGA hands back to the CA."""

    query: str
    result: RetrievalResult | None = None
    claims: list[str] = field(default_factory=list)
    evidence_ids: list[int] = field(default_factory=list)
    used_fallback: bool = False
    diagnostics: dict[str, Any] = field(default_factory=dict)

    @property
    def n_evidence(self) -> int:
        return len(self.evidence_ids)

    def supports(self, claim: str) -> bool:
        if self.result is None:
            return False
        return self.result.supports(claim)

    def as_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "claims": self.claims,
            "evidence_ids": self.evidence_ids,
            "used_fallback": self.used_fallback,
            "diagnostics": self.diagnostics,
        }


class KnowledgeGraphAgent:
    def __init__(self, llm: LLMBackend, registry, ctx, graph: KnowledgeGraph | None = None,
                 config: dict[str, Any] | None = None) -> None:
        self.llm = llm
        self.registry = registry
        self.ctx = ctx
        self.graph = graph
        self.config = config or {}

    def retrieve(self, instruction: str, state: State, *,
                 query: str | None = None) -> EvidenceContext:
        """``c_t = R_K(q̃_t, G_t)`` through the ``kg_retrieve`` tool, then phrased as claims."""
        retrieval_query = _retrieval_query(query or instruction)
        if self.graph is not None:
            self.ctx.knowledge_graph = self.graph
        # No G_t means no R_K: the no-KG arm of Section 4.4.3 withholds kg_retrieve from the
        # library, and a checkout without scripts/build_kg.py has no store to read.
        if self.ctx.knowledge_graph is None:
            state.log("knowledge_graph", "retrieve.unavailable")
            return EvidenceContext(query=retrieval_query,
                                   diagnostics={"error": "no knowledge graph G_t available"})

        result = self.registry.execute("kg_retrieve", {"query": retrieval_query},
                                       self.ctx, state)
        if not result.ok:
            state.log("knowledge_graph", "retrieve.failed", error=result.error)
            return EvidenceContext(query=retrieval_query,
                                   diagnostics={"error": result.error})

        matched = result.values
        state.log("knowledge_graph", "retrieved",
                  n=matched["n_retrieved"], evidence_ids=matched["evidence_ids"],
                  p=matched["p_prefilter"], tau=matched["tau_floor"])

        payload = {
            "kind": "answer",
            "question": instruction,
            "required_outputs": ["claims"],
            "computed": {"claims": matched["claims"][:5]},
            "evidence_ids": matched["evidence_ids"],
        }
        response = self.llm.complete(as_messages([
            msg("system", _SYSTEM),
            msg("user", _USER.format(
                instruction=instruction,
                graph=json.dumps(_graph_view(self.ctx.knowledge_graph), default=str),
            ) + render_task(payload)),
        ]))
        body = response.json()
        claims = [str(c) for c in body.get("claims") or matched["claims"][:5]]
        # c_t is the retrieval output, so its identifiers are the tool's, not the model's;
        # the model only phrases the claims, and a citation failure surfaces as
        # literature_claims with no ids in the critic's evidence-grounding check.
        ids = [int(i) for i in matched["evidence_ids"]]

        return EvidenceContext(
            query=retrieval_query,
            claims=claims,
            evidence_ids=ids,
            used_fallback=bool(matched["used_fallback_top_k0"]),
            diagnostics={
                "p_prefilter": matched["p_prefilter"],
                "tau_floor": matched["tau_floor"],
                "mu": matched["mu"],
                "sigma": matched["sigma"],
                "k_final": matched["k_final"],
                "expanded_from": matched["expanded_from"],
                "n_retrieved": matched["n_retrieved"],
                "source_documents": matched["source_documents"],
            },
        )


def _retrieval_query(text: str) -> str:
    """Strip the instruction scaffolding so the embedding sees the topical sentence only."""
    return " ".join(text.split())[:600]


def _graph_view(graph: KnowledgeGraph | None) -> dict[str, Any]:
    if graph is None:
        return {"triples": 0, "entities": 0, "relations": 0}
    return graph.stats()
