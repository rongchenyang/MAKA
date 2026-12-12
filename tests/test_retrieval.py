"""Section 3.3: the KGA's retrieval operator R_K(q, G_t) on G_t = (V_t, E_t, R_t).

Three numbers in this algorithm are stated but not pinned by the paper -- the pre-filter
width p, the floor tau and the k_*/k_0 clamp -- and they are exactly what these tests fix.
The graph is built by hand with a scripted embedder so the scores are known in advance
rather than inherited from whichever model happens to be loaded.
"""

from __future__ import annotations

import math
import re

import numpy as np
import pytest

from maka.kg.graph import KnowledgeGraph


class ScriptedEmbedder:
    """v_i = [similarity_i, 0, ...], so a dot product with q = [1, 0, ...] is the set value."""

    dim = 4

    def __init__(self, sims: dict[int, float]):
        self.sims = sims
        self.pattern = re.compile(r"^t(\d+) ")

    def encode(self, text: str) -> list[float]:
        m = self.pattern.match(text)
        value = self.sims.get(int(m.group(1)), 0.0) if m else 0.0
        return [value, 0.0, 0.0, 0.0]


def make_graph(sims: dict[int, float], shared: dict[int, str] | None = None) -> KnowledgeGraph:
    """``sims`` indexes triple id -> similarity; ``shared`` puts an entity name on both ends
    of the listed triples so the hop-1 expansion has somewhere to go."""
    kg = KnowledgeGraph()
    for tid, sim in sims.items():
        ent = (shared or {}).get(tid, f"e{tid}")
        kg.add_triple(f"t{tid}", "relates_to", ent, document="doc")
    kg.embed(ScriptedEmbedder(sims))
    return kg


Q = [1.0, 0.0, 0.0, 0.0]
N = 100


def scores(n: int) -> dict[int, float]:
    """Harmonic, so a few triples sit far above the pre-filter mean and the strict floor
    has something to keep; a near-flat ranking would make tau exceed the maximum and turn
    every query into the fallback case."""
    return {i: 1.0 / (i + 1) for i in range(n)}


def test_prefilter_width_is_p_equals_min_n_max_m_ceiling_alpha_n():
    kg = make_graph(scores(N))

    res = kg.retrieve(Q, alpha=0.05, min_retained=32)

    assert res.n_stored == N
    assert res.p == min(N, max(32, math.ceil(0.05 * N))) == 32


def test_prefilter_honours_the_retention_floor_when_alpha_n_is_smaller():
    kg = make_graph(scores(20))

    res = kg.retrieve(Q, alpha=0.05, min_retained=32)

    # ceil(0.05 * 20) = 1 < 32, and the whole graph is smaller than the floor
    assert res.p == 20


def test_prefilter_grows_past_the_floor_with_the_graph():
    kg = make_graph(scores(2000))

    res = kg.retrieve(Q, alpha=0.05, min_retained=32)

    assert res.p == 100


def test_floor_tau_is_mu_plus_two_sigma_of_the_prefiltered_scores():
    kg = make_graph(scores(N))

    res = kg.retrieve(Q, alpha=0.05, min_retained=32, sigma_multiplier=2.0)

    top_p = sorted(scores(N).values(), reverse=True)[: res.p]
    mu = sum(top_p) / len(top_p)
    sigma = math.sqrt(sum((x - mu) ** 2 for x in top_p) / len(top_p))

    assert res.mu == pytest.approx(mu)
    assert res.sigma == pytest.approx(sigma)
    assert res.tau == pytest.approx(mu + 2.0 * sigma)
    assert not res.used_fallback
    # the floor is what makes the retained set small: only the harmonic head clears it
    assert all(m.score >= res.tau for m in res.context if m.hop == 0)


def test_when_nothing_clears_the_floor_the_top_k0_fallback_is_used():
    """A pre-filter that is half high and half low has mu = (high + low) / 2 and
    sigma = (high - low) / 2, so tau = high + (high - low) / 2 sits above the maximum and
    the strict floor would return an empty context; the documented fallback must fire."""
    sims = {i: (1.0 if i < 16 else 0.0 if i < 32 else -1.0) for i in range(N)}
    kg = make_graph(sims)

    res = kg.retrieve(Q, alpha=0.05, min_retained=32, top_k0=24)

    assert res.used_fallback
    assert res.sigma == pytest.approx(0.5)
    assert len(res.context) == 24


def test_k_star_is_a_cap_parameter_not_a_minimum_to_pad_up_to():
    """The clamp k = min(k_0, max(k_*, |passing|)) bounds what the ranking may keep; it does
    not invent triples when the strict floor is that selective.  Both arms stay inside k_0."""
    kg = make_graph(scores(N))

    selective = kg.retrieve(Q, alpha=0.5, min_retained=32, top_k_star=8, top_k0=24)
    padded = kg.retrieve(Q, alpha=0.05, min_retained=32, top_k_star=8, top_k0=24)

    assert selective.used_fallback is False
    assert len(selective.context) == 2          # only 1/(i+1) >= tau for i = 0, 1
    assert selective.k == 2
    assert len(padded.context) <= 24


def test_neighbourhood_expansion_reaches_hop_one_through_a_shared_entity():
    """A strict floor leaves room under k_0, which is where the bounded expansion earns its
    keep: the two triples sharing the head entity's name come back as hop-1 context."""
    sims = scores(50)
    kg = make_graph(sims, shared={0: "wear", 40: "wear", 41: "wear"})

    res = kg.retrieve(Q, depth=2, breadth=8, alpha=0.05, min_retained=32, top_k0=24)

    assert {m.hop for m in res.context} == {0, 1}
    assert max(m.hop for m in res.context) <= 2
    hop1 = [m.triple.triple_id for m in res.context if m.hop == 1]
    assert sorted(hop1) == [40, 41]


def test_expansion_is_bounded_by_breadth_per_frontier_node():
    sims = {i: 1.0 - i / 200.0 for i in range(60)}
    # one hub entity with 40 neighbours: breadth caps what a single frontier node may add
    kg = make_graph(sims, shared={0: "hub", **{i: "hub" for i in range(10, 50)}})

    res = kg.retrieve(Q, depth=1, breadth=3, alpha=0.5, min_retained=32, top_k_star=8, top_k0=24)

    n_hop1 = sum(1 for m in res.context if m.hop == 1)
    assert n_hop1 <= 3 * sum(1 for m in res.context if m.hop == 0)


def test_no_entity_is_visited_twice():
    sims = {i: 1.0 - i / 200.0 for i in range(60)}
    kg = make_graph(sims, shared={0: "hub", **{i: "hub" for i in range(5, 55)}})

    res = kg.retrieve(Q, depth=2, breadth=8)

    ids = [m.triple.triple_id for m in res.context]
    assert len(ids) == len(set(ids))


def test_retrieve_before_embed_is_a_loud_error():
    kg = KnowledgeGraph()
    kg.add_triple("a", "r", "b")

    with pytest.raises(RuntimeError, match="embed"):
        kg.retrieve(Q)


def test_empty_graph_retrieves_nothing_rather_than_dividing_by_zero():
    kg = KnowledgeGraph()
    kg.embed(ScriptedEmbedder({}))

    res = kg.retrieve(Q)

    assert res.context == []
    assert res.n_stored == 0


def test_context_similarity_enters_the_score_with_lambda():
    """score_i = v_i . q + lambda * u_i . q, so a triple in a well-matching context outranks
    an identical-similarity triple in a poor one."""
    kg = KnowledgeGraph()
    sims = {0: 0.5, 1: 0.5}
    for tid, sim in sims.items():
        kg.add_triple(f"t{tid}", "r", f"e{tid}", context_id=tid, document="doc")
    kg.contexts[0] = "hot spot"
    kg.contexts[1] = "unrelated"

    class ContextEmbedder:
        dim = 4

        def encode(self, text: str) -> list[float]:
            if text == "hot spot":
                return [1.0, 0.0, 0.0, 0.0]      # u_0 . q
            if text == "unrelated":
                return [0.0, 0.0, 0.0, 0.0]      # u_1 . q
            if text.startswith("t0") or text.startswith("t1"):
                return [0.5, 0.0, 0.0, 0.0]      # equal v_i . q for both triples
            return [0.0, 0.0, 0.0, 0.0]

    kg.embed(ContextEmbedder())
    res = kg.retrieve(Q, lambda_context=0.35, alpha=0.5, min_retained=32)

    by_id = {m.triple.triple_id: m for m in res.context}
    assert by_id[0].base_similarity == pytest.approx(by_id[1].base_similarity)
    assert by_id[0].context_similarity == pytest.approx(1.0)
    assert by_id[1].context_similarity == pytest.approx(0.0)
    assert by_id[0].score == pytest.approx(0.5 + 0.35)
    assert by_id[1].score == pytest.approx(0.5)
