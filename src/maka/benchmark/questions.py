"""The question sets of Section 4.4.

Section 4.4.1 grades "75 questions ... 25 questions per level", where the levels count the
tool calls a correct answer needs (L1 one call, L2 two, L3 three or more).  Section 4.4.3
uses another 75 open-ended questions plus multiple-choice items.  Nothing here is fitted to
an outcome: each template is written so that its *intent* -- and therefore its gold
``tau_{1:K}`` -- is fixed by the wording, and the selection (pair keys, parts, target part)
is swept over the paper's own index range 2+17 ... 16+31, parts 2-16 (Section 4.1).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Sequence

from ..constants import ALL_PAIR_KEYS, N_PARTS, N_TOOL_QUESTIONS_PER_LEVEL, PAIR_INDEX_END
from ..planning import INTENTS, build_plan

LEVELS: tuple[str, ...] = ("L1", "L2", "L3")

#: Topical stems for the knowledge-graph questions of Section 4.4.3.  Each one names a
#: subject the four source documents of Section 4.3 actually cover.
KG_TOPICS: tuple[str, ...] = (
    "tool wear mechanisms",
    "cutting temperature and tool life",
    "sustainable cutting fluids",
    "machining deformation of thin walls",
    "tool deflection limits",
    "surface finish of machined parts",
    "feed rate and chip load",
)


@dataclass
class Question:
    """One benchmark item: the user query plus the plan a correct answer requires."""

    qid: str
    level: str
    intent: str
    text: str
    selection: dict[str, Any] = field(default_factory=dict)
    n_gold_calls: int = 0

    def plan(self):
        return build_plan(self.text, intent=self.intent, **self.selection)

    def as_dict(self) -> dict[str, Any]:
        return {"qid": self.qid, "level": self.level, "intent": self.intent,
                "text": self.text, "n_gold_calls": self.n_gold_calls,
                "gold_tools": self.plan().tools()}


# --- templates ----------------------------------------------------------------------
# (intent, level, template).  ``{a}``/``{b}`` are pair keys, ``{n}`` a part index,
# ``{topic}`` a knowledge-graph subject.
_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    ("mean_deviation", "L1", "What is the mean per-surface deviation for pairs {a} to {b}?"),
    ("std_deviation", "L1",
     "Report the point-wise standard deviation of the per-surface deviation for pairs {a} to {b}."),
    ("pathing", "L1", "Compute the pathing deviation p_k for pairs {a} to {b}."),
    ("evidence", "L1", "What does the literature say about {topic}?"),
    ("variability", "L2",
     "How much process variability is left for pairs {a} to {b} once the pathing term is removed?"),
    ("drift", "L2", "Estimate the spanwise wear drift for pairs {a} to {b}."),
    ("residual", "L2",
     "What is the residual systematic deviation at part {n} for pairs {a} to {b}?"),
    ("attribution", "L2",
     "Split the deviation of pairs {a} to {b} at part {n} into pathing, compliance and drift shares."),
    ("evidence_check", "L2",
     "How large is the machining knowledge graph, and what does it retrieve about {topic}?"),
    ("compensation", "L3",
     "Compute the radius and length tool offsets for pairs {a} to {b} at part {n}."),
    ("risk_review", "L3",
     "Are the drift-based tool offsets for pairs {a} to {b} at part {n} within the shop-floor bounds?"),
    ("explain_with_kg", "L3",
     "Explain the compliance contribution at part {n} for pairs {a} to {b} with cited evidence."),
)


def _selections(i: int) -> dict[str, Any]:
    """A sweep of inspection selections; index ``i`` walks the 15 pair keys of Table 4."""
    a = i % len(ALL_PAIR_KEYS)
    b = min(len(ALL_PAIR_KEYS) - 1, a + 1 + i % 5)
    pair_keys = list(ALL_PAIR_KEYS[a:b + 1])
    parts = [int(k.split("+")[0]) for k in pair_keys]
    n = parts[min(len(parts) - 1, i % len(parts))]
    sel: dict[str, Any] = {"pair_keys": pair_keys, "parts": parts, "target_part": n}
    if i % 4 == 0:                      # some items ask a whole machine span, not a window
        sel["parts"] = list(range(2, N_PARTS + 1))
    return sel


def tool_use_questions(per_level: int = N_TOOL_QUESTIONS_PER_LEVEL) -> list[Question]:
    """25 items per level of Section 4.4.1, cycled over the templates and the selections."""
    out: list[Question] = []
    by_level: dict[str, list[tuple[str, str]]] = {lvl: [] for lvl in LEVELS}
    for intent, level, text in _TEMPLATES:
        by_level[level].append((intent, text))
    for level in LEVELS:
        pool = by_level[level]
        for i in range(per_level):
            intent, template = pool[i % len(pool)]
            sel = _selections(i + LEVELS.index(level) * 3)
            text = template.format(a=sel["pair_keys"][0], b=sel["pair_keys"][-1],
                                   n=sel["target_part"], topic=KG_TOPICS[i % len(KG_TOPICS)])
            plan = build_plan(text, intent=intent, **sel)
            out.append(Question(f"{level}{i + 1:02d}", level, intent, text, sel, plan.n_calls))
    return out


def kg_questions(n: int = 75) -> list[Question]:
    """The 75 open-ended items of Section 4.4.3: every one is answerable only from ``G_t``."""
    stems = (
        "What does the literature say about {topic}?",
        "Which constraints on {topic} are documented for Ti-6Al-4V machining?",
        "Explain the mechanism behind {topic} and cite the source.",
        "What best practice for {topic} can be traced to a published study?",
        "Summarise the reported evidence on {topic}.",
    )
    out: list[Question] = []
    for i in range(n):
        topic = KG_TOPICS[i % len(KG_TOPICS)]
        text = stems[i % len(stems)].format(topic=topic)
        out.append(Question(f"K{i + 1:02d}", "L1", "evidence", text,
                            {"retrieval_query": topic, "query": topic}, 1))
    return out


# --- multiple choice ----------------------------------------------------------------
@dataclass
class MCQItem:
    qid: str
    stem: str
    options: list[str]
    gold: int
    gold_term: str                  # the phrase that must survive retrieval for a correct pick

    def as_dict(self) -> dict[str, Any]:
        return {"qid": self.qid, "stem": self.stem, "options": list(self.options),
                "gold": self.gold, "gold_term": self.gold_term}


# Each correct option paraphrases one of the semantic triples the four source documents
# actually contribute (Table 3), and ``gold_term`` is a phrase that occurs verbatim in that
# triple, so "a distractor is beaten only if the evidence survives retrieval" tests the
# graph rather than the wording chosen here.
_MCQ_SPECS: tuple[tuple[str, tuple[str, ...], int, str], ...] = (
    ("How does the feed rate affect flank wear in turning of titanium alloy?",
     ("Feed rate increases flank wear",
      "Flank wear is independent of the feed rate",
      "Flank wear falls as the feed rate rises",
      "Flank wear only appears once the tool is new"),
     0, "flank wear"),
    ("What effect does cutting speed have on crater wear?",
     ("Cutting speed increases crater wear",
      "Crater wear is unaffected by cutting speed",
      "Crater wear falls as speed rises",
      "Crater wear needs flood coolant to appear at all"),
     0, "crater wear"),
    ("What happens to tool life as cutting speed rises?",
     ("Tool life reduces as cutting speed increases",
      "Tool life rises with cutting speed",
      "Tool life is independent of cutting speed",
      "Tool life doubles at every speed increment"),
     0, "tool life"),
    ("Which wear mechanism dominates above the critical tool-chip interface temperature?",
     ("Diffusion wear", "Abrasion only", "Adhesion only", "None of these"),
     0, "diffusion wear"),
    ("What happens to surface roughness as flank wear grows?",
     ("Surface roughness ra increases as flank wear grows",
      "Roughness falls as flank wear grows",
      "Roughness is unrelated to flank wear",
      "Flank wear lowers the roughness average"),
     0, "surface roughness"),
    ("How does dry machining affect tool wear and surface roughness ra?",
     ("Dry machining increases tool wear and surface roughness",
      "Dry machining reduces tool wear",
      "Dry machining improves the surface finish",
      "Cooling has no measurable effect on wear"),
     0, "dry machining"),
    ("What does a higher spray pressure do in minimum-quantity cooling?",
     ("It reduces cutting temperature up to a saturation point",
      "It raises cutting temperature without limit",
      "It has no thermal effect at all",
      "It increases fluid consumption only"),
     0, "spray pressure"),
    ("What increases the coverage of the aerosol mist on the machined surface?",
     ("Spray pressure", "Tool overhang", "Spindle speed only", "Depth of cut"),
     0, "aerosol mist"),
    ("Number of support points reduces what on a thin wall?",
     ("Machining deformation", "Tool wear", "Surface roughness", "Cutting temperature"),
     0, "support points"),
    ("Where does machining deformation concentrate on a bladed part?",
     ("At the blade tip and leading edge", "At the root of the platform",
      "Uniformly across the web", "At the fixture interface"),
     0, "blade tip"),
    ("What triggers the documented tool change?",
     ("Flank wear reaching the tool-change limit", "Spindle temperature alone",
      "The colour of the chips", "Runtime hours only"),
     0, "tool change"),
    ("Built-up edge formation is reported to be promoted by",
     ("Low cutting speed", "High cutting speed", "Flood coolant", "A larger rake angle"),
     0, "built up edge"),
)


def mcq_items() -> list[MCQItem]:
    out = []
    for i, (stem, options, gold, term) in enumerate(_MCQ_SPECS, start=1):
        out.append(MCQItem(f"M{i:02d}", stem, list(options), gold, term))
    return out


def load_selection(text: str) -> dict[str, Any]:
    """Recover an inspection selection mentioned in free text (used by the case study)."""
    keys = re.findall(r"(?<!\d)(\d{1,2})\+(\d{1,3})(?!\d)", text)
    pair_keys = [f"{a}+{b}" for a, b in keys]
    parts = [int(a) for a, _ in keys]
    return {"pair_keys": pair_keys, "parts": parts or list(range(2, PAIR_INDEX_END + 1))}


def question_set(size: int | None = None) -> dict[str, list[Question]]:
    """All three sets at once, keyed by protocol name."""
    tool = tool_use_questions()
    return {
        "tool_use": tool if size is None else tool[:size],
        "kg_open": kg_questions(size or 75),
        "kg_mcq": [],
    }


__all__ = ["Question", "MCQItem", "LEVELS", "KG_TOPICS", "INTENTS",
           "tool_use_questions", "kg_questions", "mcq_items", "load_selection",
           "question_set"]
