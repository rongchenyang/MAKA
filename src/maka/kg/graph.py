"""Symbolic graph ``G_t = (V_t, E_t, R_t)`` and the Section 3.3 retrieval algorithm."""

from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np


@dataclass
class Triple:
    triple_id: int
    subject: str
    predicate: str
    object: str
    description: str = ""
    figure_reference: str = ""
    document: str = ""
    context_id: int = -1

    def text(self) -> str:
        return f"{self.subject} {self.predicate} {self.object} {self.description}"

    def as_row(self) -> dict[str, Any]:
        return {
            "triple_id": self.triple_id,
            "ENTITY_1": self.subject,
            "RELATIONSHIP_TYPE": self.predicate,
            "ENTITY_2": self.object,
            "RELATIONSHIP_DESCRIPTION": self.description,
            "FIGURE_REFERENCE": self.figure_reference,
            "document": self.document,
            "context_id": self.context_id,
        }


@dataclass
class MatchedTriple:
    triple: Triple
    score: float
    base_similarity: float
    context_similarity: float
    hop: int = 0

    @property
    def evidence_id(self) -> int:
        return self.triple.triple_id


@dataclass
class RetrievalResult:
    context: list[MatchedTriple]
    query: str = ""
    p: int = 0
    tau: float = float("nan")
    mu: float = float("nan")
    sigma: float = float("nan")
    n_stored: int = 0
    used_fallback: bool = False
    k: int = 0
    expanded_from: int = 0

    @property
    def evidence_ids(self) -> list[int]:
        return [m.evidence_id for m in self.context]

    def supports(self, claim: str) -> bool:
        return any(claim.lower() in m.triple.text().lower() for m in self.context)

    def entities(self) -> list[str]:
        out: list[str] = []
        for m in self.context:
            out.extend([m.triple.subject, m.triple.object])
        return sorted(set(out))

    def summary(self) -> dict[str, Any]:
        return {
            "n_retrieved": len(self.context),
            "p_prefilter": self.p,
            "tau_floor": self.tau,
            "mu": self.mu,
            "sigma": self.sigma,
            "used_fallback_top_k0": self.used_fallback,
            "k_final": self.k,
            "expanded_from": self.expanded_from,
            "evidence_ids": self.evidence_ids,
        }


class KnowledgeGraph:
    """``G_t = (V_t, E_t, R_t)`` with the retrieval operator ``R_K`` of Section 3.3."""

    def __init__(self) -> None:
        self.triples: list[Triple] = []
        self.contexts: dict[int, str] = {}
        self._entity_ids: dict[str, int] = {}
        self._relation_ids: dict[str, int] = {}
        self._entity_index: dict[int, list[int]] = {}
        self._v: np.ndarray | None = None
        self._u: np.ndarray | None = None

    # --- construction -------------------------------------------------------------
    def entity_id(self, name: str) -> int:
        key = name.strip()
        if key not in self._entity_ids:
            self._entity_ids[key] = len(self._entity_ids)
        return self._entity_ids[key]

    def relation_id(self, name: str) -> int:
        key = name.strip()
        if key not in self._relation_ids:
            self._relation_ids[key] = len(self._relation_ids)
        return self._relation_ids[key]

    def add_triple(self, subject: str, predicate: str, obj: str, description: str = "",
                   figure_reference: str = "", document: str = "", context_id: int = -1) -> Triple:
        t = Triple(
            triple_id=len(self.triples),
            subject=self.canonical(subject),
            predicate=predicate.strip(),
            object=self.canonical(obj),
            description=description.strip(),
            figure_reference=figure_reference.strip(),
            document=document,
            context_id=context_id,
        )
        self.triples.append(t)
        self.entity_id(t.subject)
        self.entity_id(t.object)
        self.relation_id(t.predicate)
        return t

    @staticmethod
    def canonical(name: str) -> str:
        return " ".join((name or "").split()).lower()

    def add_context(self, context_id: int, text: str) -> None:
        self.contexts.setdefault(context_id, text)

    # --- indices ------------------------------------------------------------------
    @property
    def is_embedded(self) -> bool:
        return self._v is not None

    def _build_indices(self) -> None:
        self._entity_index = {}
        for t in self.triples:
            for ent in (t.subject, t.object):
                self._entity_index.setdefault(ent, []).append(t.triple_id)

    def embed(self, embedder) -> None:
        """Cache ``v_i`` (triple + context) and ``u_i`` (context) of Section 3.3."""
        self._build_indices()
        v_texts, u_texts = [], []
        for t in self.triples:
            ctx = self.contexts.get(t.context_id, "")
            v_texts.append(f"{t.subject} {t.predicate} {t.object} {ctx}")
            u_texts.append(ctx)
        self._v = np.array([embedder.encode(x) for x in v_texts], dtype=float) if v_texts else np.zeros((0, embedder.dim))
        self._u = np.array([embedder.encode(x) for x in u_texts], dtype=float) if u_texts else np.zeros((0, embedder.dim))

    # --- Section 3.3 retrieval ------------------------------------------------------
    def retrieve(
        self,
        query_embedding: Sequence[float],
        lambda_context: float = 0.35,
        alpha: float = 0.05,
        min_retained: int = 32,
        top_k_star: int = 8,
        top_k0: int = 24,
        sigma_multiplier: float = 2.0,
        depth: int = 2,
        breadth: int = 8,
    ) -> RetrievalResult:
        q = np.asarray(query_embedding, dtype=float)
        if self._v is None:
            raise RuntimeError("call embed() before retrieve()")
        N = len(self.triples)
        if N == 0:
            return RetrievalResult(context=[], n_stored=0)

        base = self._v @ q
        ctx_sim = self._u @ q
        score = base + lambda_context * ctx_sim

        p = min(N, max(min_retained, math.ceil(alpha * N)))
        pre_idx = np.argsort(-base)[:p]

        s_p = score[pre_idx]
        mu = float(s_p.mean())
        sigma = float(s_p.std(ddof=0)) if s_p.size > 1 else 0.0
        tau = mu + sigma_multiplier * sigma

        passing = [int(i) for i in pre_idx if score[i] >= tau]
        used_fallback = False
        if not passing:
            passing = [int(i) for i in pre_idx[np.argsort(-s_p)[:top_k0]]]
            used_fallback = True

        # "with k bounded within [k_*, k_0]"
        k = int(min(top_k0, max(top_k_star, len(passing))))
        passing = passing[:k]

        selected: dict[int, MatchedTriple] = {}
        for i in passing:
            t = self.triples[i]
            selected[i] = MatchedTriple(t, float(score[i]), float(base[i]), float(ctx_sim[i]), hop=0)

        # bounded neighborhood expansion over shared entities, with a visited set
        frontier = list(passing)
        visited = set(passing)
        for hop in range(1, depth + 1):
            nxt: list[int] = []
            for tid in frontier:
                t = self.triples[tid]
                candidates: set[int] = set()
                for ent in (t.subject, t.object):
                    candidates.update(self._entity_index.get(ent, []))
                candidates -= visited
                if not candidates:
                    continue
                ranked = sorted(candidates, key=lambda i: -score[i])[:breadth]
                for i in ranked:
                    visited.add(i)
                    nxt.append(i)
                    selected[i] = MatchedTriple(
                        self.triples[i], float(score[i]), float(base[i]), float(ctx_sim[i]), hop=hop
                    )
            frontier = nxt
            if not frontier:
                break

        ordered = sorted(selected.values(), key=lambda m: -m.score)
        # "with k bounded within [k_*, k_0]" caps what is handed back, so the expansion can
        # only ever add context inside the same budget the ranking was cut at.
        n_before = len(ordered)
        ordered = ordered[:top_k0]
        return RetrievalResult(
            context=ordered,
            query="",
            p=int(p),
            tau=float(tau),
            mu=mu,
            sigma=sigma,
            n_stored=N,
            used_fallback=used_fallback,
            k=len(ordered),
            expanded_from=n_before,
        )

    # --- evidence checking for the critic -------------------------------------------
    def has_evidence(self, triple_ids: Iterable[int]) -> bool:
        ids = {t.triple_id for t in self.triples}
        return all(i in ids for i in triple_ids)

    def triple(self, triple_id: int) -> Triple:
        return self.triples[triple_id]

    def support_score(self, embedder, text: str) -> float:
        """max_i cos(text, v_i): how close the nearest statement in ``G_t`` comes to ``text``.

        Protocol 3 needs this for the no-KG arm as well as the KG arm: a sentence the model
        remembers is only "supported" if the literature really says something like it.
        """
        if self._v is None:
            raise RuntimeError("call embed() before support_score()")
        q = np.asarray(embedder.encode(text), dtype=float)
        if self._v.size == 0:
            return 0.0
        return float(max(0.0, float((self._v @ q).max())))

    # --- statistics ------------------------------------------------------------------
    def stats(self) -> dict[str, int]:
        return {
            "triples": len(self.triples),
            "entities": len(self._entity_ids),
            "relations": len(self._relation_ids),
            "contexts": len(self.contexts),
        }

    def per_document_stats(self) -> dict[str, dict[str, int]]:
        out: dict[str, dict[str, int]] = {}
        for t in self.triples:
            d = out.setdefault(t.document, {"triples": 0, "entities": set(), "relations": set()})  # type: ignore[dict-item]
            d["triples"] += 1
            d["entities"].add(t.subject)      # type: ignore[union-attr]
            d["entities"].add(t.object)        # type: ignore[union-attr]
            d["relations"].add(t.predicate)    # type: ignore[union-attr]
        return {
            doc: {"triples": v["triples"], "entities": len(v["entities"]), "relations": len(v["relations"])}  # type: ignore[arg-type]
            for doc, v in out.items()
        }

    # --- persistence -----------------------------------------------------------------
    def to_sqlite(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        cur = con.cursor()
        cur.executescript(
            """
            DROP TABLE IF EXISTS triples;
            DROP TABLE IF EXISTS entities;
            DROP TABLE IF EXISTS relations;
            DROP TABLE IF EXISTS contexts;
            CREATE TABLE triples(
                triple_id INTEGER PRIMARY KEY, subject TEXT, predicate TEXT, object TEXT,
                description TEXT, figure_reference TEXT, document TEXT, context_id INTEGER);
            CREATE TABLE entities(entity_id INTEGER PRIMARY KEY, name TEXT UNIQUE);
            CREATE TABLE relations(relation_id INTEGER PRIMARY KEY, name TEXT UNIQUE);
            CREATE TABLE contexts(context_id INTEGER PRIMARY KEY, text TEXT);
            CREATE INDEX idx_triples_subject ON triples(subject);
            CREATE INDEX idx_triples_object ON triples(object);
            CREATE INDEX idx_triples_document ON triples(document);
            """
        )
        cur.executemany(
            "INSERT INTO triples VALUES (?,?,?,?,?,?,?,?)",
            [(t.triple_id, t.subject, t.predicate, t.object, t.description,
              t.figure_reference, t.document, t.context_id) for t in self.triples],
        )
        cur.executemany("INSERT INTO entities VALUES (?,?)",
                        [(i, n) for n, i in self._entity_ids.items()])
        cur.executemany("INSERT INTO relations VALUES (?,?)",
                        [(i, n) for n, i in self._relation_ids.items()])
        cur.executemany("INSERT INTO contexts VALUES (?,?)", list(self.contexts.items()))
        con.commit()
        con.close()
        return path

    @classmethod
    def from_sqlite(cls, path: Path) -> "KnowledgeGraph":
        con = sqlite3.connect(path)
        cur = con.cursor()
        kg = cls()
        for row in cur.execute("SELECT context_id, text FROM contexts"):
            kg.add_context(int(row[0]), row[1])
        for row in cur.execute(
            "SELECT triple_id, subject, predicate, object, description, figure_reference,"
            " document, context_id FROM triples ORDER BY triple_id"
        ):
            t = Triple(*row)
            kg.triples.append(t)
            kg.entity_id(t.subject)
            kg.entity_id(t.object)
            kg.relation_id(t.predicate)
        con.close()
        kg._build_indices()
        return kg

    def __len__(self) -> int:
        return len(self.triples)

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        s = self.stats()
        return f"KnowledgeGraph(triples={s['triples']}, entities={s['entities']}, relations={s['relations']})"
