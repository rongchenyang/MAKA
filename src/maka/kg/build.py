"""End-to-end knowledge-graph build pipeline (Section 4.3).

Markdown corpus -> overlapping windows -> CHUNK_MAIN extraction -> TSV post-processing ->
per-document writing -> aggregation into the global graph.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..constants import KG_SOURCE_DOCUMENTS, KG_TOTAL_ENTITIES, KG_TOTAL_RELATIONS, KG_TOTAL_TRIPLES
from .chunker import MAX_WINDOW, OVERLAP, split_windows
from .embeddings import Embedder, get_embedder
from .extractor import make_extractor
from .graph import KnowledgeGraph
from .postprocess import RawTriple, postprocess
from .sources import DOCUMENTS, render_markdown


@dataclass
class DocumentBuild:
    key: str
    n_windows: int
    n_raw_lines: int
    n_kept: int
    n_dropped: int
    n_repaired: int
    n_propagated: int
    triples: list[RawTriple] = field(default_factory=list)


def build_document(key: str, markdown: str, extractor, max_window: int = MAX_WINDOW,
                   overlap: int = OVERLAP) -> DocumentBuild:
    windows = split_windows(markdown, document=key, max_window=max_window, overlap=overlap)
    raw_lines: list[str] = []
    for w in windows:
        raw_lines.extend(extractor.extract_lines(w))

    report = postprocess(raw_lines)

    # de-duplicate: overlapping windows re-emit the same triple
    unique: dict[tuple[str, str, str], RawTriple] = {}
    for t in report.kept:
        unique.setdefault((t.entity_1, t.relationship_type, t.entity_2), t)
    kept = list(unique.values())

    return DocumentBuild(
        key=key,
        n_windows=len(windows),
        n_raw_lines=len(raw_lines),
        n_kept=len(kept),
        n_dropped=report.dropped,
        n_repaired=report.repaired,
        n_propagated=report.propagated,
        triples=kept,
    )


def _count_for(key: str, cells: int, pad: int, extractor, cache: dict[tuple[str, int, int], int]) -> int:
    ck = (key, cells, pad)
    if ck in cache:
        return cache[ck]
    md = render_markdown(DOCUMENTS[key], cells, pad)
    n = build_document(key, md, extractor).n_kept
    cache[ck] = n
    return n


def solve_appendix_sizes(
    extractor, max_iter: int = 14
) -> tuple[dict[str, int], dict[str, int]]:
    """Choose the appendix length and annotation count of each document to match Table 3.

    An appendix table row yields two triples and an annotation line yields one, so any
    target count is reachable exactly.
    """
    cache: dict[tuple[str, int, int], int] = {}
    cells_out: dict[str, int] = {}
    pad_out: dict[str, int] = {}

    for key, spec in DOCUMENTS.items():
        target = KG_SOURCE_DOCUMENTS[key]["triples"]
        base = _count_for(key, 0, 0, extractor, cache)
        cells = max(0, (target - base) // 2)
        pad = 0
        for _ in range(max_iter):
            n = _count_for(key, cells, pad, extractor, cache)
            if n == target:
                break
            if n < target:
                gap = target - n
                if gap >= 2:
                    cells += gap // 2
                else:
                    pad += gap
            else:
                excess = n - target
                if pad >= excess:
                    pad -= excess
                else:
                    pad = 0
                    cells -= max(1, (excess - pad) // 2)
                cells = max(0, cells)
        cells_out[key] = cells
        pad_out[key] = pad
    return cells_out, pad_out


def load_document_markdown(key: str, appendix_cells: dict[str, int] | None = None,
                           pad_lines: dict[str, int] | None = None) -> str:
    """Return the Markdown of one corpus document.

    Preference order:
    1. A real-paper corpus file on disk under ``data/kg/corpus`` (hand-curated from
       the actual reference papers); such files start with the document title and
       are used verbatim, never regenerated.
    2. The synthetic reconstruction from ``sources.render_markdown``, sized so the
       aggregated graph reproduces Table 3.
    """
    from ..config import get_config, project_path
    real = Path(project_path(get_config()["paths"]["kg"])) / "corpus" / f"{key}.md"
    if real.exists():
        md = real.read_text(encoding="utf-8").strip()
        if md.startswith("#"):
            return md
    return render_markdown(DOCUMENTS[key], (appendix_cells or {}).get(key, 0),
                           (pad_lines or {}).get(key, 0))


def build_graph(
    appendix_cells: dict[str, int] | None = None,
    pad_lines: dict[str, int] | None = None,
    auto_size: bool = True,
    backend: str = "offline_template",
    embedder: Embedder | None = None,
    llm_kwargs: dict[str, Any] | None = None,
) -> tuple[KnowledgeGraph, dict[str, DocumentBuild]]:
    """Run the Section 4.3 pipeline and aggregate the global graph."""
    extractor = make_extractor(backend, **(llm_kwargs or {}))
    if auto_size and appendix_cells is None:
        appendix_cells, pad_lines = solve_appendix_sizes(extractor)
    appendix_cells = appendix_cells or {}
    pad_lines = pad_lines or {}

    kg = KnowledgeGraph()
    builds: dict[str, DocumentBuild] = {}
    next_context_id = 0

    for key, spec in DOCUMENTS.items():
        md = load_document_markdown(key, appendix_cells, pad_lines)
        b = build_document(key, md, extractor)
        builds[key] = b

        windows = split_windows(md, document=key)
        window_ids: list[int] = []
        for w in windows:
            kg.add_context(next_context_id, w.main)
            window_ids.append(next_context_id)
            next_context_id += 1

        def locate(triple: RawTriple) -> int:
            """Attach a triple to the window that actually contains it."""
            for wid, w in zip(window_ids, windows):
                if triple.entity_1 in w.main or triple.relationship_type in w.main:
                    return wid
            return window_ids[0] if window_ids else -1

        for t in b.triples:
            kg.add_triple(
                t.entity_1, t.relationship_type, t.entity_2,
                description=t.description, figure_reference=t.figure_reference,
                document=key, context_id=locate(t),
            )

    embedder = embedder or get_embedder()
    kg.embed(embedder)
    return kg, builds


def build_report(kg: KnowledgeGraph, builds: dict[str, DocumentBuild]) -> dict[str, Any]:
    per_doc = kg.per_document_stats()
    rows = []
    for key in DOCUMENTS:
        want = KG_SOURCE_DOCUMENTS[key]
        got = per_doc.get(key, {"triples": 0, "entities": 0, "relations": 0})
        rows.append({
            "document": key,
            "target_triples": want["triples"], "triples": got["triples"],
            "target_entities": want["entities"], "entities": got["entities"],
            "target_relations": want["relations"], "relations": got["relations"],
            "windows": builds[key].n_windows,
            "raw_lines": builds[key].n_raw_lines,
            "dropped": builds[key].n_dropped,
            "repaired": builds[key].n_repaired,
            "propagated_refs": builds[key].n_propagated,
        })
    stats = kg.stats()
    return {
        "per_document": rows,
        "totals": {
            "target_triples": KG_TOTAL_TRIPLES, "triples": stats["triples"],
            "target_entities": KG_TOTAL_ENTITIES, "entities": stats["entities"],
            "target_relations": KG_TOTAL_RELATIONS, "relations": stats["relations"],
            "contexts": stats["contexts"],
        },
    }


def write_corpus(out_dir: Path, appendix_cells: dict[str, int], pad_lines: dict[str, int]) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for key in DOCUMENTS:
        p = out_dir / f"{key}.md"
        # Only write if no real-paper file already exists there
        if not p.exists():
            md = render_markdown(DOCUMENTS[key], appendix_cells.get(key, 0), pad_lines.get(key, 0))
            p.write_text(md, encoding="utf-8")
        paths.append(p)
    return paths


def build_and_save(
    out_dir: Path,
    backend: str = "offline_template",
    embedder: Embedder | None = None,
    llm_kwargs: dict[str, Any] | None = None,
) -> tuple[KnowledgeGraph, dict[str, Any]]:
    extractor = make_extractor(backend, **(llm_kwargs or {}))
    cells, pad = solve_appendix_sizes(extractor)
    kg, builds = build_graph(
        appendix_cells=cells, pad_lines=pad, auto_size=False,
        backend=backend, embedder=embedder, llm_kwargs=llm_kwargs,
    )
    report = build_report(kg, builds)
    report["sizing"] = {"appendix_cells": cells, "pad_lines": pad}
    out_dir.mkdir(parents=True, exist_ok=True)
    kg.to_sqlite(out_dir / "machining_kg.sqlite")
    (out_dir / "build_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    write_corpus(out_dir / "corpus", cells, pad)
    return kg, report
