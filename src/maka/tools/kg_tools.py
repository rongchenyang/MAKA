"""Knowledge-graph tools of Table 2, category "Knowledge retrieval".

These are the two entry points the Knowledge Graph Agent exposes to the Analysis Agent:

``kg_initial``    materialise ``G_t = (V_t, E_t, R_t)`` and report its size,
``kg_retrieve``   ``c_t = R_K(q_t, G_t)`` -- the Section 3.3 retrieval algorithm.

Retrieval returns evidence identifiers so that the Critic agent can run its
"evidence grounding" check over the claims that support the final answer.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from ..config import get_config, project_path
from ..kg.embeddings import get_embedder
from ..kg.graph import KnowledgeGraph
from .registry import ToolContext, ToolRegistry, ToolResult


def _embedder(ctx: ToolContext, cfg: dict[str, Any]):
    emb = ctx.extras.get("embedder")
    if emb is None:
        emb = get_embedder(cfg)
        ctx.extras["embedder"] = emb
    return emb


def _load_graph(ctx: ToolContext, path: Path | None) -> KnowledgeGraph:
    """Load ``G_t`` from SQLite, building the corpus first if it has never been built."""
    from ..kg.build import build_and_save

    kg_path = Path(path) if path is not None else project_path("data/kg/machining_kg.sqlite")
    if kg_path.exists():
        kg = KnowledgeGraph.from_sqlite(kg_path)
    else:
        kg, _ = build_and_save(kg_path.parent)
    ctx.knowledge_graph = kg
    return kg


def register(reg: ToolRegistry) -> None:
    def kg_initial(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        cfg = get_config()["kg_retrieval"]
        kg = ctx.knowledge_graph
        if kg is None:
            kg = _load_graph(ctx, args.get("path"))
        if not kg.is_embedded:
            kg.embed(_embedder(ctx, cfg))
        stats = kg.stats()
        from ..constants import KG_TOTAL_ENTITIES, KG_TOTAL_RELATIONS, KG_TOTAL_TRIPLES

        return ToolResult(
            output_ref="",
            tool="kg_initial", step=state.turn,
            values={
                "n_triples": stats["triples"],
                "n_entities": stats["entities"],
                "n_relations": stats["relations"],
                "n_contexts": stats["contexts"],
                "target_n_triples": KG_TOTAL_TRIPLES,
                "target_n_entities": KG_TOTAL_ENTITIES,
                "target_n_relations": KG_TOTAL_RELATIONS,
                "embedding_dim": int(cfg["embedding_dim"]),
                "documents": sorted({t.document for t in kg.triples}),
            },
            table=pd.DataFrame(
                [{"metric": k, "value": v} for k, v in stats.items()]
            ),
        )

    def kg_retrieve(args: dict[str, Any], ctx: ToolContext, state) -> ToolResult:
        cfg_all = get_config()
        cfg = cfg_all["kg_retrieval"]
        kg = ctx.knowledge_graph
        if kg is None:
            kg = _load_graph(ctx, args.get("path"))
        if not kg.is_embedded:
            kg.embed(_embedder(ctx, cfg))

        query = str(args.get("query") or "")
        emb = _embedder(ctx, cfg)
        res = kg.retrieve(
            emb.encode(query),
            lambda_context=float(cfg["lambda_context"]),
            alpha=float(cfg["alpha"]),
            min_retained=int(cfg["min_retained"]),
            top_k_star=int(cfg["top_k_star"]),
            top_k0=int(cfg["top_k0"]),
            sigma_multiplier=float(cfg["sigma_multiplier"]),
            depth=int(cfg["depth_M"]),
            breadth=int(cfg["breadth_M"]),
        )
        res.query = query

        rows = [
            {
                "triple_id": m.triple.triple_id,
                "ENTITY_1": m.triple.subject,
                "RELATIONSHIP_TYPE": m.triple.predicate,
                "ENTITY_2": m.triple.object,
                "RELATIONSHIP_DESCRIPTION": m.triple.description,
                "FIGURE_REFERENCE": m.triple.figure_reference,
                "document": m.triple.document,
                "score": round(m.score, 6),
                "hop": m.hop,
            }
            for m in res.context
        ]

        return ToolResult(
            output_ref="",
            tool="kg_retrieve", step=state.turn,
            values={
                "query": query,
                "evidence_ids": res.evidence_ids,
                "n_retrieved": len(res.context),
                "p_prefilter": res.p,
                "tau_floor": res.tau,
                "mu": res.mu,
                "sigma": res.sigma,
                "used_fallback_top_k0": res.used_fallback,
                "k_final": res.k,
                "expanded_from": res.expanded_from,
                "claims": [m.triple.description for m in res.context],
                "source_documents": sorted({m.triple.document for m in res.context}),
                "definition": "s_i = cos(q_t, v_i) + lambda * cos(q_t, u_i); "
                              "p = min(N, max(m, ceil(alpha N))); tau = mu + 2 sigma",
            },
            table=pd.DataFrame(rows),
        )

    reg.tool(kg_initial, "kg_initial", "knowledge_retrieval",
             "Initialise the machining knowledge graph G_t and report its size.",
             optional_args={"path": None})
    reg.tool(kg_retrieve, "kg_retrieve", "knowledge_retrieval",
             "Retrieve the Section 3.3 retrieval context c_t for a query.",
             required_args=("query",), optional_args={"path": None})
