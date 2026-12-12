"""Paper constants used across the reproduction.

Values come from the MAKA paper (arXiv:2605.04003v1). Each entry records where it was
taken from so the reproduction can be audited against the original text.
"""

from __future__ import annotations

from dataclasses import dataclass

# --- Section 3.4: critic decisions -------------------------------------------------
DECISION_ACCEPT = "accept"
DECISION_REVISE = "revise"
DECISION_ESCALATE = "escalate"
CRITIC_DECISIONS = (DECISION_ACCEPT, DECISION_REVISE, DECISION_ESCALATE)

# --- Section 3.1 / Figure 1: agent identifiers -------------------------------------
AGENT_CENTRAL = "central"
AGENT_ANALYSIS = "analysis"
AGENT_KNOWLEDGE = "knowledge_graph"
AGENT_CRITIC = "critic"
AGENT_IDS = (AGENT_ANALYSIS, AGENT_KNOWLEDGE)

# --- Section 3.5: fixed tool tilt --------------------------------------------------
TOOL_TILT_DEG = 25.0

# --- Table 2: tool identifiers exposed to MAKA -------------------------------------
TOOL_CATEGORIES: dict[str, tuple[str, ...]] = {
    "data_loading": ("compute_inspection_pairs", "fetch_inspection_slices"),
    "statistics_indexing": (
        "rb_compute_values",
        "rb_compute_average",
        "rb_compute_std_dev",
        "rb_compute_level",
        "rb_compute_position_in_level",
    ),
    "pathing_projection": ("rb_compute_pathing_dev",),
    "drift_variability_proxies": (
        "rb_compute_wear_drift",
        "rb_compute_process_variability",
        "rb_compute_residual_systematic",
    ),
    "attribution_metrics": ("rb_compute_attribution_fractions",),
    "compensation_geometry": (
        "rb_compute_tool_length",
        "rb_compute_radius_offset",
        "rb_compute_pair_tool_comp",
    ),
    "knowledge_retrieval": ("kg_initial", "kg_retrieve"),
}

ALL_TOOLS: tuple[str, ...] = tuple(
    name for names in TOOL_CATEGORIES.values() for name in names
)

# Tools that only touch infrastructure and therefore do not count against the
# tool-selection score (Section 4.4.2: "excluding infrastructure-only helper calls").
INFRA_TOOLS: frozenset[str] = frozenset({"compute_inspection_pairs", "fetch_inspection_slices"})

# Section 3.3: the KGA's work is the single retrieval c_t = R_K(q̃_t, G_t), so a query that
# retrieval can answer needs no AA.  kg_initial is a graph-management call, which only the
# AA can place inside a tau_{1:K}, so it does pull a query onto the AA route.
KG_PATH_TOOLS: frozenset[str] = frozenset({"kg_retrieve"})

# --- Section 4.1: experimental setup ----------------------------------------------
N_PARTS = 16
N_INSPECTION_POINTS = 30
PAIR_INDEX_START = 2
PAIR_INDEX_END = 16
PAIR_OFFSET = 15  # pair key is i + (i + 15)
N_OPERATIONS = 10

OPERATIONS: tuple[str, ...] = (
    "tip_engage",
    "top_half_rough",
    "top_half_semi_finish",
    "bottom_half_rough",
    "bottom_half_semi_finish",
    "platform_outer_rough",
    "platform_outer_finish",
    "platform_top_finish",
    "blade_finish",
    "tip_finish",
)

# --- Section 4.3: knowledge graph source documents (Table 3) ----------------------
KG_SOURCE_DOCUMENTS: dict[str, dict[str, int]] = {
    "ref38_cutting_temperature_rsm": {"triples": 827, "entities": 978, "relations": 324},
    "ref39_tool_wear_mechanism": {"triples": 673, "entities": 802, "relations": 249},
    "ref40_sustainable_cutting_fluids": {"triples": 541, "entities": 707, "relations": 239},
    "ref41_machining_deformation": {"triples": 660, "entities": 914, "relations": 339},
}
KG_TOTAL_TRIPLES = 2701
KG_TOTAL_ENTITIES = 3401
KG_TOTAL_RELATIONS = 1151

# --- Section 4.4: benchmark sizes -------------------------------------------------
N_TOOL_QUESTIONS_TOTAL = 75
N_TOOL_QUESTIONS_PER_LEVEL = 25
TOOL_LEVELS: tuple[str, ...] = ("L1", "L2", "L3")
N_KG_QUESTIONS = 75
DEFAULT_DROP_PROBABILITY = 0.3

# minimum tool-call count per level (Section 4.4.1)
LEVEL_MIN_CALLS = {"L1": 1, "L2": 2, "L3": 3}


def pair_key(i: int) -> str:
    """Pair-key convention of Section 4.1: ``i + (i+15)``."""
    return f"{i}+{i + PAIR_OFFSET}"


def parse_pair_key(key: str) -> tuple[int, int]:
    a, b = key.split("+")
    return int(a), int(b)


ALL_PAIR_KEYS: tuple[str, ...] = tuple(
    pair_key(i) for i in range(PAIR_INDEX_START, PAIR_INDEX_END + 1)
)


@dataclass(frozen=True)
class PaperNumbers:
    """Values quoted verbatim from the paper, for the delta tables."""

    critic_mean_f1_without: float = 0.2919
    critic_mean_f1_with: float = 0.6697
    critic_improved_tools_pct: float = 58.67
    critic_reduced_missing_pct: float = 62.22
    critic_full_recovery_pct: float = 61.19
    kg_open_no_kg: float = 0.3462
    kg_open_with_kg: float = 0.4736
    kg_open_gain: float = 0.1274
    kg_open_time_no_kg_s: float = 0.7305
    kg_open_time_kg_s: float = 2.6496
    kg_mcq_no_kg: float = 0.4733
    kg_mcq_with_kg: float = 0.5733
    kg_mcq_gain: float = 0.1000
    kg_mcq_time_no_kg_s: float = 0.2413
    kg_mcq_time_kg_s: float = 1.6002
    loop_runtime_s: float = 4.3


PAPER = PaperNumbers()
