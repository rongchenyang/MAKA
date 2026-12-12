"""Section 3.4: the four CRA check classes and the critique budget L of Equation 2.

``findings`` is rule-level and calls no model, which is what makes the checks auditable;
only the accept / revise / escalate choice inside ``review`` is the LLM's, and even that is
bounded by L rather than left to the model's discretion.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from maka.agents.critic import CriticAgent
from maka.config import get_config
from maka.constants import DECISION_ACCEPT, DECISION_ESCALATE, DECISION_REVISE
from maka.llm.base import make_llm
from maka.state import State

CFG = get_config()["critic"]


def analysis(**outputs):
    return SimpleNamespace(outputs=outputs, raw_calls=[], steps=[])


def critic(profile: str = "GPT-OSS-20b", seed: int = 3) -> CriticAgent:
    return CriticAgent(make_llm("simulated", profile=profile, seed=seed), config=CFG)


def test_clean_candidate_produces_no_findings():
    c = critic()
    answer = {"answer": "mean deviation 0.014 in", "ungrounded_claims": [], "missing_outputs": []}

    assert c.findings("average deviation for 2+17", answer,
                      analysis(pair_keys=["2+17"], Trc_in=[0.001]), None) == []


def test_intent_alignment_names_the_pairs_the_query_asked_for():
    c = critic()
    issues = c.findings("average deviation for pairs 2+17 and 8+23", {},
                        analysis(pair_keys=["2+17"]), None)

    assert any("intent alignment" in i and "8+23" in i for i in issues)


def test_tool_grounding_flags_a_number_with_no_output_identifier():
    c = critic()
    issues = c.findings("q", {"ungrounded_claims": ["s_bar_k"], "missing_outputs": []},
                        analysis(pair_keys=["2+17"]), None)

    assert any("tool grounding" in i and "s_bar_k" in i for i in issues)


def test_tool_grounding_flags_a_required_output_that_was_never_reported():
    c = critic()
    issues = c.findings("q", {"ungrounded_claims": [], "missing_outputs": ["w_eps_in"]},
                        analysis(), None)

    assert any("never reported" in i for i in issues)


def test_evidence_grounding_flags_uncited_literature_claims():
    c = critic()
    issues = c.findings("q", {"literature_claims": ["wear accelerates at higher SFM"],
                              "cited_evidence_ids": []}, None, None)

    assert any("evidence grounding" in i for i in issues)


def test_evidence_grounding_flags_a_citation_outside_the_retrieved_context():
    c = critic()
    evidence = SimpleNamespace(evidence_ids=[1, 2, 3])
    issues = c.findings("q", {"literature_claims": ["x"], "cited_evidence_ids": [99]},
                        None, evidence)

    assert any("99" in i for i in issues)


def test_safety_bounds_reject_an_offset_past_the_shop_floor_limit():
    c = critic()
    over = float(CFG["safety"]["max_radius_offset_in"]) * 2.0

    issues = c.findings("q", {}, analysis(Trc_in=[over]), None)

    assert any("safety bounds" in i and "radius" in i for i in issues)


def test_safety_bounds_reject_a_dominant_drift_share():
    c = critic()
    limit = float(CFG["safety"]["max_drift_fraction"])

    issues = c.findings("q", {}, analysis(phi_drift=[limit + 0.1]), None)

    assert any("drift explains" in i for i in issues)


def test_variability_proxy_above_the_threshold_is_a_validity_flag_not_a_silence():
    c = critic()
    issues = c.findings("q", {}, analysis(psi_variability=[
        float(CFG["safety"]["max_variability_proxy"]) + 0.5]), None)

    assert any("validity bounds" in i and "low confidence" in i for i in issues)


def test_review_accepts_a_clean_candidate():
    c = critic()
    state = State()

    critique = c.review("q", {"ungrounded_claims": [], "missing_outputs": []}, analysis(), None,
                        state)

    assert critique.decision == DECISION_ACCEPT
    assert critique.accepted
    assert state.critique_invocations == 0


def test_a_dirty_candidate_is_revised_or_escalated_at_the_profiled_detection_rate():
    """The CRA is itself a model, so it misses; Section 4.4.2 measures that rather than
    assuming it away.  What must never happen is an *unbounded* refinement loop."""
    dirty = {"ungrounded_claims": ["s_bar_k"], "missing_outputs": []}
    decisions = [critic(seed=s).review("q", dirty, analysis(), None, State()).decision
                 for s in range(60)]

    caught = [d for d in decisions if d != DECISION_ACCEPT]
    assert len(caught) / len(decisions) >= 0.85
    assert set(caught) <= {DECISION_REVISE, DECISION_ESCALATE}


def test_the_budget_counter_only_moves_on_a_revise():
    c = critic()
    state = State()
    seen = []
    for _ in range(6):
        critique = c.review("q", {"ungrounded_claims": ["s_bar_k"], "missing_outputs": []},
                            analysis(), None, state)
        seen.append((critique.decision, state.critique_invocations))

    counters = [n for _, n in seen]
    assert counters == sorted(counters)                      # never decreases
    assert counters[-1] <= int(CFG["critique_budget_L"])     # never past L
    for (decision, after), (_, before) in zip(seen[1:], seen):
        assert after - before == (1 if decision == DECISION_REVISE else 0)


def test_the_critique_budget_L_caps_how_many_times_one_query_can_be_sent_back():
    """Equation 2's d_t in {accept, revise, escalate}: past L revises the CRA must stop
    refining and hand the decision to the human."""
    budget = int(CFG["critique_budget_L"])
    c = critic()
    state = State()
    state.critique_invocations = budget

    critique = c.review("q", {"ungrounded_claims": ["s_bar_k"], "missing_outputs": []},
                        analysis(), None, state)

    assert critique.decision == DECISION_ESCALATE
    assert critique.escalated


def test_only_the_four_documented_check_classes_appear():
    c = critic()
    answer = {"ungrounded_claims": ["x"], "missing_outputs": ["y"],
              "literature_claims": ["z"], "cited_evidence_ids": []}
    issues = c.findings("average deviation for pairs 2+17 and 8+23", answer,
                        analysis(pair_keys=["2+17"], Trc_in=[0.02], phi_drift=[0.99]), None)

    prefixes = {i.split(":")[0] for i in issues}
    assert prefixes <= {"intent alignment", "tool grounding", "evidence grounding",
                        "safety bounds", "validity bounds"}
    assert len(issues) >= 4
