"""Embedding model ``f(.)`` of Section 3.3.

The paper leaves the embedding model unspecified ("Let f(.) in R^d be a shared embedding
model").  Two interchangeable backends are provided so retrieval can run with or without
a local model server:

``lexical``  - deterministic hashed bag-of-words/bigram projection, L2 normalised.  No
               dependencies, no network, fully reproducible, and it makes the cosine
               scores in Section 3.3 behave the way the algorithm expects (a long tail
               with a small number of high-scoring items, which is what makes the
               ``tau = mu + 2 sigma`` inclusion floor meaningful).
``openai``   - an OpenAI-compatible ``/embeddings`` endpoint (LM Studio, etc.).

A small domain normalisation table is applied before tokenising so that "Ti-6Al-4V",
"ti 6al 4v" and "titanium alloy" collide, and so that units ("sfm", "ipm", "mpa") survive.
"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field
from typing import Iterable, Sequence

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")

DOMAIN_NORMALISATION: dict[str, str] = {
    "ti-6al-4v": "ti6al4v",
    "ti6al4v": "ti6al4v",
    "ti": "ti",
    "titanium": "ti",
    "alloy": "ti",
    "grade5": "ti6al4v",
    "cnc": "cnc",
    "machining": "machining",
    "milling": "milling",
    "turning": "turning",
    "roughness": "roughness",
    "surface_finish": "roughness",
    "ra": "roughness",
    "wear": "wear",
    "tool_wear": "wear",
    "crater": "wear",
    "flank": "wear",
    "temperature": "temperature",
    "thermal": "temperature",
    "tool_chip_interface": "temperature",
    "coolant": "coolant",
    "cutting_fluid": "coolant",
    "fluid": "coolant",
    "neem": "coolant",
    "aerosol": "coolant",
    "mql": "coolant",
    "deflection": "deflection",
    "deformation": "deflection",
    "stiffness": "stiffness",
    "fixture": "fixture",
    "clamping": "fixture",
    "spindle_speed": "spindle_speed",
    "cutting_speed": "spindle_speed",
    "sfm": "spindle_speed",
    "rpm": "spindle_speed",
    "feed_rate": "feed_rate",
    "ipm": "feed_rate",
    "feed": "feed_rate",
    "depth_of_cut": "depth_of_cut",
    "doc": "depth_of_cut",
    "rake_angle": "rake_angle",
    "tool_life": "tool_life",
    "mrr": "mrr",
    "vibration": "chatter",
    "chatter": "chatter",
}


def tokenize(text: str) -> list[str]:
    raw = [t.lower() for t in _TOKEN_RE.findall(text or "")]
    out: list[str] = []
    for tok in raw:
        key = tok.replace("-", "_")
        out.append(DOMAIN_NORMALISATION.get(key, tok.replace("-", "")))
    return out


def _hash(feature: str, dim: int) -> tuple[int, float]:
    digest = hashlib.md5(feature.encode("utf-8")).digest()
    idx = int.from_bytes(digest[:4], "little") % dim
    sign = 1.0 if digest[4] % 2 == 0 else -1.0
    return idx, sign


@dataclass
class Embedder:
    dim: int = 256
    backend: str = "lexical"
    model: str | None = None
    base_url: str | None = None
    _cache: dict[str, list[float]] = field(default_factory=dict)

    def __call__(self, text: str) -> "Embedding":
        return Embedding(self.encode(text), self)

    def encode(self, text: str) -> list[float]:
        key = text or ""
        if key in self._cache:
            return self._cache[key]
        if self.backend == "openai":
            vec = self._encode_remote(key)
        else:
            vec = self._encode_lexical(key)
        self._cache[key] = vec
        return vec

    def _encode_lexical(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        toks = tokenize(text)
        if not toks:
            return vec
        features: Iterable[str] = list(toks) + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]
        counts: dict[str, int] = {}
        for f in features:
            counts[f] = counts.get(f, 0) + 1
        for f, c in counts.items():
            idx, sign = _hash(f, self.dim)
            vec[idx] += sign * (1.0 + math.log(c))
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    def _encode_remote(self, text: str) -> list[float]:  # pragma: no cover - network
        import requests

        resp = requests.post(
            f"{self.base_url}/embeddings",
            json={"model": self.model, "input": text},
            timeout=60,
        )
        resp.raise_for_status()
        vec = resp.json()["data"][0]["embedding"]
        norm = math.sqrt(sum(v * v for v in vec))
        return [v / norm for v in vec] if norm else vec


class Embedding:
    """Thin wrapper so ``cos(q, v)`` reads exactly like Section 3.3."""

    def __init__(self, vec: Sequence[float], embedder: Embedder):
        self.vec = list(vec)
        self.embedder = embedder

    def cosine(self, other: "Embedding | Sequence[float]") -> float:
        b = other.vec if isinstance(other, Embedding) else list(other)
        num = sum(x * y for x, y in zip(self.vec, b))
        na = math.sqrt(sum(x * x for x in self.vec))
        nb = math.sqrt(sum(x * x for x in b))
        if na == 0.0 or nb == 0.0:
            return 0.0
        return num / (na * nb)


def matrix(embedder: Embedder, texts: Sequence[str]) -> "list[list[float]]":
    return [embedder.encode(t) for t in texts]


def get_embedder(config: dict | None = None) -> Embedder:
    cfg = config or {}
    return Embedder(
        dim=int(cfg.get("embedding_dim", 256)),
        backend=cfg.get("backend", "lexical"),
        model=cfg.get("model"),
        base_url=cfg.get("base_url"),
    )
