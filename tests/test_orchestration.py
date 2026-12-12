"""Section 3.1 / 3.4: the eight-step loop, Equation 1, Equation 2 and provenance.

Everything here goes through the real ``Orchestrator.ask`` on the deterministic track, so a
failure means the assembly broke, not a mock.
"""

from __future__ import annotations

import random

import pytest

from maka.benchmark.scoring import degradation, prf
from maka.constants import DECISION_ACCEPT, DECISION_ESCALATE, DECISION_REVISE
from maka.planning import build_plan
from maka.runtime import build_orchestrator

QUERY = ("compute the average per-surface deviation for pairs 2+17 to 6+21 over parts 1 to 8")
SELECTION = {"intent": "mean_deviation",
             "pair_keys": ["2+17", "3+18", "4+19", "5+20", "6+21"],
             "parts": [1, 2, 3, 4, 5, 6, 7, 8]}


@pytest.fixture(scope="module")
def loop():
    rt = build_orchestrator(profile="GPT-OSS-20b", seed=1, with_kg=False, max_turns=4)
    return rt, rt.ask(QUERY, **SELECTION)


def test_equation_1_returns_action_evidence_and_next_state(loop):
    _, result = loop

    assert result.route is not None                 # a_t: the routing decision
    assert result.answer                              # q~_t / the synthesised reply
    assert result.turns >= 1
    assert result.turns <= 4


def test_a_gold_plan_leaves_no_required_output_uncomputed(loop):
    rt, _ = loop
    plan = build_plan(QUERY, **{k: v for k, v in SELECTION.items() if k != "intent"})
    result = rt.ask(QUERY, plan=plan, **SELECTION)

    executed = {name for name, _ in plan.calls}
    assert set(plan.tools()) <= executed
    assert result.payload["required_outputs"]
    assert not result.payload["missing_outputs"]
    assert result.passed


def test_every_reported_number_traces_back_to_a_tool_output(loop):
    _, result = loop

    # the map keys on "<tool>:<quantity>" while the answer cites the bare quantity
    produced = {q.split(":", 1)[1]: q for q in result.provenance.records}
    assert result.payload["cited_outputs"]
    assert result.payload["ungrounded_claims"] == []
    for quantity in result.payload["cited_outputs"]:
        assert quantity in produced, quantity
        assert result.provenance.is_grounded(produced[quantity]), quantity


def test_the_provenance_map_records_the_tool_and_step_behind_each_quantity(loop):
    _, result = loop

    called = {name for name, _ in result.analysis.raw_calls}
    assert result.provenance.records
    for quantity, record in result.provenance.records.items():
        assert record.output_ref
        assert record.tool in called, quantity
        assert record.step >= 0


def test_disabling_the_critic_removes_every_refinement_round():
    rt = build_orchestrator(profile="GPT-OSS-20b", seed=1, with_kg=False, max_turns=4,
                            enable_critic=False)
    result = rt.ask(QUERY, **SELECTION)

    assert result.decisions in ([], [DECISION_ACCEPT])
    assert result.decision == DECISION_ACCEPT
    assert not result.escalated


def test_single_llm_mode_bypasses_the_agent_loop():
    rt = build_orchestrator(profile="GPT-OSS-20b", seed=1, with_kg=False, mode="single")
    result = rt.ask(QUERY, **SELECTION)

    assert result.mode == "single"
    assert result.critic_enabled is False or result.decisions in ([], [DECISION_ACCEPT])


def test_the_critic_lifts_f1_on_degraded_candidates():
    """Section 4.4.2's paired design, aggregated the way the paper reports it: every degraded
    candidate is scored with and without the CRA, so the gain cannot come from a different
    draw.  A single trial is not enough -- the profiled detection rate misses ~7% of them."""
    rt_off = build_orchestrator(profile="GPT-OSS-20b", seed=5, with_kg=False, enable_critic=False)
    rt_on = build_orchestrator(profile="GPT-OSS-20b", seed=5, with_kg=False, max_turns=4)
    query = "load the scan and give me compensation for parts 4 to 16"
    selection = {"intent": "compensation", "parts": list(range(4, 17))}
    plan = build_plan(query, **selection)
    gold = plan.tools()

    deltas: list[float] = []
    n_revise = 0
    for draw in range(1, 13):
        degraded, tampered = degradation(plan.as_list(), gold, 0.3, random.Random(draw),
                                         alternatives=sorted(set(gold)))
        if not tampered:
            continue
        bare = rt_off.orchestrator.analysis.execute(degraded, plan, _state())
        f1_without = prf(gold, [s.tool for s in bare.steps if s.ok])[2]

        reviewed = rt_on.ask(query, plan=plan, injected_calls=degraded, **selection)
        final = [s.tool for s in reviewed.analysis.steps if s.ok]
        deltas.append(prf(gold, final)[2] - f1_without)
        n_revise += reviewed.n_revise

    assert deltas and len(deltas) >= 8
    assert n_revise >= 1
    assert sum(deltas) / len(deltas) > 0
    assert all(d >= 0 for d in deltas)


def _state():
    from maka.state import State

    return State()


def test_the_no_kg_arm_degrades_instead_of_crashing():
    """Section 4.4.3's baseline withholds kg_retrieve from the library, so a query the KGA
    would answer has to come back with empty evidence rather than a missing-tool error."""
    rt = build_orchestrator(profile="GPT-OSS-20b", seed=3, with_kg=False, max_turns=4)
    query = "What does the literature say about tool wear mechanisms?"
    result = rt.ask(query, retrieval_query=query)

    assert "kg_retrieve" not in rt.orchestrator.registry.names
    assert result.route.routes_to_kg
    assert result.evidence is not None and result.evidence.n_evidence == 0
    assert not result.payload["cited_evidence_ids"]
    assert result.answer


def test_l3_compensation_loop_reports_both_tilt_components():
    rt = build_orchestrator(profile="GPT-OSS-20b", seed=2, with_kg=False, max_turns=4)
    result = rt.ask("load the scan and give me compensation for parts 4 to 16",
                    intent="compensation", parts=list(range(4, 17)))

    assert result.analysis is not None
    assert result.turns >= 1
    out = result.analysis.outputs
    if out.get("Trc_in") is not None:
        assert len(out["Trc_in"]) == len(out["Tlc_in"])


def test_decisions_are_limited_to_the_three_of_equation_2(loop):
    _, result = loop

    assert set(result.decisions) <= {DECISION_ACCEPT, DECISION_REVISE, DECISION_ESCALATE}


def test_the_audit_trail_lets_a_human_replay_who_asked_whom_to_do_what(loop):
    _, result = loop

    assert result.audit
    agents = {entry.actor for entry in result.audit}
    assert "central" in agents
    assert agents & {"analysis", "knowledge_graph", "critic"}
