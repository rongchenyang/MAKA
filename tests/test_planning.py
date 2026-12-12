"""Section 3.2 (tau_{1:K}, z_k = T_{j_k}(x_k), the `$from` bindings) and the router contract.

The router is the only LLM-decided object in the loop, so its output is schema-checked before
anything downstream trusts it; ``pi_D`` is the fallback that has to satisfy the same check.
"""

from __future__ import annotations

import pytest

from maka.constants import ALL_TOOLS, LEVEL_MIN_CALLS
from maka.planning import LEVEL_OF_INTENT, build_plan, intent_for, resolve_args
from maka.schema import deterministic_route, validate_router_output

QUERIES = [
    "compute the average per-surface deviation for pairs 2+17 to 6+21 over parts 1 to 8",
    "what is the drift slope across the last four parts",
    "give me compensation for parts 4 to 16",
    "why does the tip region deflect more than the root",
    "list documented best practices for cutting fluid selection",
    "is the wear offset on pair 14+29 within safe limits",
]


@pytest.mark.parametrize("query", QUERIES)
def test_pi_D_output_satisfies_the_router_schema(query):
    summary = {"datasets": ["inspection_pairs.csv"], "summaries": [], "machine": "Trak VMC10si"}

    route = deterministic_route(query, summary)

    assert validate_router_output(route).ok, validate_router_output(route).errors
    assert route["_source"] == "pi_D"


def test_pi_D_without_a_loaded_dataset_cannot_route_to_the_analysis_agent():
    """No scan data means nothing to compute; retrieval is the only honest path."""
    route = deterministic_route("compute the average deviation for parts 1 to 4", {"datasets": []})

    assert route["references"]["files"] == []
    assert validate_router_output(route).ok
    assert route["tool_categories"] == ["knowledge_retrieval"]


def test_router_rejects_an_identifier_that_is_not_in_the_library():
    route = deterministic_route("compute the average deviation", {"datasets": ["x"]})
    route["references"]["tool_ids"] = ["rb_compute_average", "rb_compute_hallucinated"]

    res = validate_router_output(route)
    assert not res.ok
    assert any("unknown tool" in e for e in res.errors)


def test_router_rejects_knowledge_graph_routing_without_a_requested_category():
    route = deterministic_route("list documented best practices for coolant", {"datasets": ["x"]})
    assert route["tool_categories"]
    route["tool_categories"] = []

    assert not validate_router_output(route).ok


def test_router_rejects_a_payload_that_is_not_the_expected_object():
    assert not validate_router_output({"agent_id": "analysis"}).ok
    assert not validate_router_output([]).ok
    assert not validate_router_output(None).ok


def test_every_intent_builds_a_plan_inside_the_library():
    for intent, level in LEVEL_OF_INTENT.items():
        plan = build_plan("q", intent=intent)

        assert plan.level == level
        assert plan.n_calls >= LEVEL_MIN_CALLS[level]
        assert plan.required_outputs
        assert set(plan.tools()) <= set(ALL_TOOLS)


def test_l3_plan_is_a_chain_not_a_single_call():
    plan = build_plan("load the scan and give me compensation for parts 4 to 16")

    assert plan.intent == "compensation"
    assert plan.level == "L3"
    assert plan.n_calls >= 2
    assert plan.as_list()[0][0] in plan.tools()


def test_from_bindings_substitute_an_earlier_steps_outputs():
    resolved, errors = resolve_args(
        {"p_pathing_in": {"$from": 1, "key": "p_pathing_in"}, "parts": [1, 2, 3]},
        {1: {"p_pathing_in": [0.001, 0.002]}},
    )

    assert errors == []
    assert resolved == {"p_pathing_in": [0.001, 0.002], "parts": [1, 2, 3]}


def test_from_binding_to_a_step_that_has_not_run_is_an_error_not_a_none():
    """Silently binding to None would let a downstream tool compute on a missing input."""
    resolved, errors = resolve_args({"p_pathing_in": {"$from": 4, "key": "p_pathing_in"}}, {1: {}})

    assert "p_pathing_in" not in resolved
    assert any("has not run" in e for e in errors)


def test_from_binding_to_a_key_the_step_did_not_produce_names_what_it_did():
    _, errors = resolve_args({"x": {"$from": 1, "key": "w_eps_in"}}, {1: {"s_bar_k": [0.01]}})

    assert any("produced" in e and "s_bar_k" in e for e in errors)


def test_intent_for_is_specific_before_generic():
    """'path' appears inside 'pathing' and 'toolpath'; a counting classifier would mis-route
    the attribution question below onto the single-call pathing plan."""
    assert intent_for("attribute the deviation into pathing, compliance and drift shares") == "attribution"
    assert intent_for("give me compensation for parts 4 to 16") == "compensation"
    assert intent_for("why does the tip deflect") == "explain_with_kg"
    assert intent_for("the average deviation per pair") == "mean_deviation"
