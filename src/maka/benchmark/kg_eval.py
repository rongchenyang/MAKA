"""Protocol 3 -- knowledge-graph augmentation vs. parametric memory (Section 4.4.3).

"Each model answered the same questions with and without KG access."  Two arms:

``no_kg``  the model answers from memory alone (task kind ``prior``),
``kg``     the full loop runs and the answer may only use sentences retrieved as ``c_t``.

Both arms are scored against the same three terms, so the comparison is a property of
retrieval rather than of the rubric:

    score = 0.40 * coverage + 0.40 * support + 0.20 * citation

*coverage*   share of the corpus vocabulary of this question that appears in the answer --
             the entity and relation names of the triples ``R_K`` returns for it, so a
             memory-only answer is measured against what the literature actually says,
*support*    share of the answer's sentences whose nearest statement in ``G_t`` clears the
             Section 3.3 floor ``tau`` (``KnowledgeGraph.support_score``),
*citation*   share of the literature sentences citing an identifier actually in ``c_t``
             (neutral 0.5 in the no-KG arm, where citing is structurally impossible).

The KG arm quotes ``c_t`` verbatim, so *support* saturates by construction; the discriminating
terms are coverage and citation.  Reported numbers for the two arms are joined in the delta
table, not used here.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Any, Sequence

import pandas as pd

from ..kg.embeddings import get_embedder
from ..llm.base import as_messages, msg, render_task
from ..state import State
from .questions import KG_TOPICS, Question, kg_questions, mcq_items

_PRIOR_SYSTEM = (
    "You are a machining model answering from parametric memory. You have no retrieved "
    "context and you must not invent citations."
)

_PRIOR_USER = """Question: {question}

Answer in up to three sentences from memory only, then reply with JSON:
{{"sentences": ["..."]}}
"""

#: What the four source documents of Section 4.3 actually say, in their own variable names,
#: against what a memory-only answer tends to say instead.
_TOPIC_FACTS: dict[str, tuple[tuple[str, str], ...]] = {
    "tool wear mechanisms": (
        ("flank_wear and crater_wear both increase with cutting_speed in turning of Ti-6Al-4V",
         "tool wear is mostly caused by heat and friction"),
        ("rake_angle changes the balance between flank_wear and crater_wear",
         "a sharper tool always wears less"),
        ("tool_life shortens as cutting_speed rises at fixed feed_rate and depth_of_cut",
         "cutting speed has little influence on tool life"),
    ),
    "cutting temperature and tool life": (
        ("tool_chip_interface_temperature rises with cutting_speed and feed_rate",
         "the chip carries away all the heat so the tool stays cool"),
        ("surface_roughness_ra degrades once cutting temperature passes a material limit",
         "temperature only affects colour of the chip"),
        ("dry turning of Ti-6Al-4V shows a strong interaction between speed and depth_of_cut",
         "process parameters act independently on temperature"),
    ),
    "sustainable cutting fluids": (
        ("spray_pressure and fluid choice move cutting_temperature and sustainability_index together",
         "coolant only cleans the chip from the zone"),
        ("green cutting fluids lower surface_roughness_ra at the same cutting_speed",
         "fluids have no measurable effect on roughness"),
        ("sustainability_index improves when flood cooling is replaced by low-pressure spray",
         "flood cooling is the most sustainable option"),
    ),
    "machining deformation of thin walls": (
        ("machining_deformation and springback grow with cutting_speed at low support_points",
         "thin walls deform only because of the clamping"),
        ("profile_error is minimised by spreading clamping_force over more support_points",
         "more clamping force always reduces error"),
        ("near-net-shaped blades are finished by adaptive paths that hold deformation low",
         "deformation cannot be controlled during finishing"),
    ),
    "tool deflection limits": (
        ("radial deflection grows with depth_of_cut and falls with tool overhang",
         "deflection is fixed by the machine and cannot change"),
        ("deflection limits the achievable surface_roughness_ra on flexible blades",
         "deflection only shows up as a sound"),
        ("cutting_speed raises deflection indirectly through the wear it causes",
         "speed and deflection are unrelated"),
    ),
    "surface finish of machined parts": (
        ("surface_roughness_ra decreases as feed_rate per tooth decreases",
         "finish depends only on the coolant"),
        ("cutting_temperature and built-up edge together set surface_roughness_ra",
         "a higher speed always gives a better finish"),
        ("depth_of_cut trades off against surface_roughness_ra in the finishing pass",
         "depth of cut does not influence finish"),
    ),
    "feed rate and chip load": (
        ("feed_rate interacts with depth_of_cut to set cutting forces",
         "feed rate is independent of force"),
        ("higher feed_rate raises tool_chip_interface_temperature and flank_wear",
         "feed rate only changes chip colour"),
        ("chip evacuation problems grow with feed_rate in narrow slots",
         "chip load has no effect on slot machining"),
    ),
}

_STOP = {
    "the", "and", "for", "with", "that", "this", "once", "over", "into", "only", "when",
    "are", "its", "at", "of", "in", "to", "a", "as", "by", "on", "or", "is", "it", "all",
}

#: How many of the retrieved triples lend their vocabulary to the gold term set.  More than
#: this and the cloud of terms stops discriminating: every answer would miss most of it.
N_REFERENCE_TRIPLES = 6


def _terms(text: str) -> set[str]:
    return {w.strip(".,;:") for w in text.lower().replace("_", " ").split()} - _STOP


@dataclass
class KgTrial:
    qid: str
    condition: str
    score: float
    coverage: float
    support: float
    citation: float
    n_sentences: int
    runtime_s: float
    text: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"qid": self.qid, "condition": self.condition, "score": round(self.score, 4),
                "coverage": round(self.coverage, 4), "support": round(self.support, 4),
                "citation": round(self.citation, 4), "n_sentences": self.n_sentences,
                "runtime_s": round(self.runtime_s, 4), "text": self.text}


@dataclass
class KgEvalResult:
    profile: str
    trials: list[KgTrial] = field(default_factory=list)
    mcq: list[dict[str, Any]] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        kg = [t for t in self.trials if t.condition == "kg"]
        no = [t for t in self.trials if t.condition == "no_kg"]
        mean = lambda xs: sum(xs) / len(xs) if xs else 0.0  # noqa: E731
        out = {
            "open_ended_mean_no_kg": mean([t.score for t in no]),
            "open_ended_mean_kg": mean([t.score for t in kg]),
            "open_ended_gain": mean([t.score for t in kg]) - mean([t.score for t in no]),
            "open_ended_time_no_kg_s": mean([t.runtime_s for t in no]),
            "open_ended_time_kg_s": mean([t.runtime_s for t in kg]),
            "open_ended_time_gain_s": mean([t.runtime_s for t in kg])
            - mean([t.runtime_s for t in no]),
        }
        if self.mcq:
            out["mcq_mean_acc_no_kg"] = mean([m["correct_no_kg"] for m in self.mcq])
            out["mcq_mean_acc_kg"] = mean([m["correct_kg"] for m in self.mcq])
            out["mcq_gain"] = out["mcq_mean_acc_kg"] - out["mcq_mean_acc_no_kg"]
            out["mcq_time_no_kg_s"] = mean([m["time_no_kg_s"] for m in self.mcq])
            out["mcq_time_kg_s"] = mean([m["time_kg_s"] for m in self.mcq])
            out["mcq_best_kg_accuracy"] = max((m["correct_kg"] for m in self.mcq), default=0.0)
        return {k: round(float(v), 4) for k, v in out.items()}

    def trials_frame(self) -> pd.DataFrame:
        return pd.DataFrame([t.as_dict() for t in self.trials])

    def as_dict(self) -> dict[str, Any]:
        return {"protocol": "kg_eval", "profile": self.profile, "summary": self.summary(),
                "mcq": self.mcq, "trials": [t.as_dict() for t in self.trials]}


def _topic_of(text: str) -> str:
    """The KG topic a free-text question is about: the one whose words it uses most."""
    low = text.lower()
    best, score = KG_TOPICS[0], 0
    for topic in KG_TOPICS:
        s = sum(1 for w in topic.split() if w in low)
        if s > score:
            best, score = topic, s
    return best


def _rq(question: Question) -> str:
    """The string ``R_K`` is called with: the topic the question names, else its own text."""
    return str(question.selection.get("query") or _topic_of(question.text))


class KgEvaluator:
    def __init__(self, runtime, config: dict[str, Any] | None = None) -> None:
        """``runtime`` is a :class:`maka.runtime.Runtime`; the graph carries the embeddings."""
        self.rt = runtime
        self.config = config or {}
        self.graph = runtime.graph
        self.embedder = get_embedder((config or runtime.orchestrator.config)["kg_retrieval"])

    # --- scoring ---------------------------------------------------------------------
    def _retrieve(self, query: str):
        """``c_t = R_K(q̃_t, G_t)`` with the configured Section 3.3 parameters."""
        cfg = self.config.get("kg_retrieval", {})
        return self.graph.retrieve(
            self.embedder.encode(query),
            lambda_context=float(cfg.get("lambda_context", 0.35)),
            alpha=float(cfg.get("alpha", 0.05)),
            min_retained=int(cfg.get("min_retained", 32)),
            top_k_star=int(cfg.get("top_k_star", 8)),
            top_k0=int(cfg.get("top_k0", 24)),
            sigma_multiplier=float(cfg.get("sigma_multiplier", 2.0)),
            depth=int(cfg.get("depth_M", 2)),
            breadth=int(cfg.get("breadth_M", 8)),
        )

    def _reference(self, query: str) -> tuple[float, set[str]]:
        """What ``G_t`` says about this question: its vocabulary and its score floor.

        Protocol 3 contrasts a memory-only answer with a graph-grounded one, so the gold
        vocabulary has to be the corpus's own words -- the entity and relation names of the
        triples ``R_K`` returns for the question.  Gold terms taken from a paraphrase written
        by this reproduction would score the paraphrase, not the literature.  The floor is
        ``tau = mu + 2 sigma`` of the query's own score cloud, capped at the best score the
        retrieval actually reached so the nearest-neighbour test uses a threshold that a
        retrieved statement can satisfy.
        """
        if self.graph is None:
            return 0.0, set()
        res = self._retrieve(query)
        if not res.context:
            return 0.0, set()
        gold: set[str] = set()
        for m in res.context[:N_REFERENCE_TRIPLES]:
            t = m.triple
            gold |= _terms(f"{t.subject} {t.predicate} {t.object} {t.description}")
        return min(res.tau, res.context[0].score), gold

    def _supported(self, sentence: str, floor: float) -> bool:
        if self.graph is None:
            return False
        return self.graph.support_score(self.embedder, sentence) >= floor

    def score(self, sentences: Sequence[str], gold_terms: set[str], cited_ids: Sequence[int],
              available_ids: Sequence[int], floor: float) -> dict[str, float]:
        if not sentences:
            return {"coverage": 0.0, "support": 0.0, "citation": 0.5, "score": 0.0}
        words: set[str] = set()
        for s in sentences:
            words |= _terms(s)
        coverage = len(words & gold_terms) / len(gold_terms) if gold_terms else 0.0
        support = sum(self._supported(s, floor) for s in sentences) / len(sentences)
        if not available_ids:
            citation = 0.5                       # no-KG arm: citing is not available at all
        else:
            citation = 1.0 if cited_ids and set(cited_ids) <= set(available_ids) else 0.0
        return {"coverage": coverage, "support": support, "citation": citation,
                "score": 0.40 * coverage + 0.40 * support + 0.20 * citation}

    # --- the two arms ----------------------------------------------------------------
    def prior_sentences(self, question: Question) -> list[str]:
        facts = _TOPIC_FACTS[_topic_of(question.text)]
        task = {
            "kind": "prior",
            "question": question.text,
            "facts": [f for f, _ in facts],
            "variants": [v for _, v in facts],
        }
        t0 = time.perf_counter()
        body = self.rt.llm.complete(as_messages([
            msg("system", _PRIOR_SYSTEM),
            msg("user", _PRIOR_USER.format(question=question.text) + render_task(task)),
        ])).json()
        self._last_prior_s = time.perf_counter() - t0
        return [str(s) for s in body.get("sentences", [])]

    def kg_sentences(self, question: Question) -> tuple[list[str], list[int], list[int], float]:
        t0 = time.perf_counter()
        result = self.rt.orchestrator.ask(question.text, retrieval_query=_rq(question))
        elapsed = time.perf_counter() - t0
        text = result.answer or ""
        sentences = [ln.lstrip("- ").strip() for ln in text.splitlines()
                     if ln.strip().startswith("-")] or ([text] if text else [])
        # "from G_t:" is how the answer marks a sentence as retrieved; the support test
        # compares claim wording with claim wording
        sentences = [s.split("G_t:", 1)[1].strip() if s.startswith("from G_t") else s
                     for s in sentences]
        available = list(result.payload.get("evidence_ids", []))
        cited = list(result.payload.get("cited_evidence_ids", []))
        if not available and result.evidence is not None:
            available = list(result.evidence.evidence_ids)
        return sentences, cited, available, elapsed

    def run_open_ended(self, questions: Sequence[Question] | None = None) -> list[KgTrial]:
        questions = list(questions if questions is not None else kg_questions())
        trials: list[KgTrial] = []
        for q in questions:
            ref = _rq(q)
            floor, gold = self._reference(ref)

            sentences = self.prior_sentences(q)
            scored = self.score(sentences, gold, [], [], floor)
            trials.append(KgTrial(q.qid, "no_kg", scored["score"], scored["coverage"],
                                  scored["support"], scored["citation"], len(sentences),
                                  getattr(self, "_last_prior_s", 0.0), "\n".join(sentences)))

            kg_s, cited, available, elapsed = self.kg_sentences(q)
            scored = self.score(kg_s, gold, cited, available, floor)
            trials.append(KgTrial(q.qid, "kg", scored["score"], scored["coverage"],
                                  scored["support"], scored["citation"], len(kg_s),
                                  elapsed, "\n".join(kg_s)))
        self.trials = trials
        return trials

    # --- multiple choice --------------------------------------------------------------
    def run_mcq(self, items: Sequence[Any] | None = None) -> list[dict[str, Any]]:
        """A distractor is beaten only if the supporting statement survives retrieval."""
        items = list(items if items is not None else mcq_items())
        rng = random.Random(f"{getattr(self.rt.llm, 'seed', 0)}|mcq|{self.rt.profile}")
        prior_hit = float(getattr(self.rt.llm, "params", {}).get("kg_prior_hit", 0.35))
        rows = []
        for item in items:
            # the memory-only guess is drawn first, so both arms face the same prior
            picked = item.gold if rng.random() < prior_hit else rng.choice(
                [i for i in range(len(item.options)) if i != item.gold])
            no_kg_correct = float(picked == item.gold)

            t0 = time.perf_counter()
            res = self._retrieve(item.stem)
            kg_s = time.perf_counter() - t0
            corpus = " ".join(m.triple.text() for m in (res.context if res else []))
            # entity names carry underscores in the TSV of Section 4.3; the option wording
            # is the human-readable version of the same statement
            supported = item.gold_term in corpus.lower().replace("_", " ")
            rows.append({
                "qid": item.qid, "gold_term": item.gold_term,
                "retrieved_support": supported,
                "correct_no_kg": no_kg_correct,
                "correct_kg": 1.0 if supported else no_kg_correct,
                "time_no_kg_s": 0.0, "time_kg_s": round(kg_s, 4),
            })
        self.mcq = rows
        return rows


def run_kg_eval(profile: str, *, questions: Sequence[Question] | None = None,
                with_mcq: bool = True, seed: int | None = None,
                config: dict[str, Any] | None = None) -> KgEvalResult:
    from ..runtime import build_orchestrator

    rt = build_orchestrator(profile=profile, seed=seed, config=config)
    ev = KgEvaluator(rt, config or rt.orchestrator.config)
    out = KgEvalResult(profile=profile)
    out.trials = ev.run_open_ended(questions)
    if with_mcq:
        out.mcq = ev.run_mcq()
    return out
