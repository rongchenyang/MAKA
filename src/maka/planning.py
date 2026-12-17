"""Task -> tool-call-sequence plans (Section 3.2 and Section 4.4.1).

A plan is the concrete ``tau_{1:K} = ((j_1, x_1), ..., (j_K, x_K))`` of Section 3.2.
Argument values may bind to an earlier step::

    {"p_pathing_in": {"$from": 1, "key": "p_pathing_in"}}

``resolve_args`` substitutes those bindings at execution time.  The binding is what makes
the levels of Section 4.4.1 real rather than cosmetic: an L3 plan cannot be emitted in the
wrong order, because step k's arguments literally reference step j < k's output.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .constants import LEVEL_MIN_CALLS

ToolCall = tuple[str, dict[str, Any]]


@dataclass
class Plan:
    intent: str
    level: str
    calls: list[ToolCall]
    note: str = ""
    required_outputs: list[str] = field(default_factory=list)

    @property
    def n_calls(self) -> int:
        return len(self.calls)

    def tools(self) -> list[str]:
        return [name for name, _ in self.calls]

    def as_list(self) -> list[list[Any]]:
        return [[name, args] for name, args in self.calls]


_SELECTION_KEYS = ("pair_keys", "parts", "pair_start", "pair_end", "part_start", "part_end")


def select(**pair: Any) -> dict[str, Any]:
    """The pair/part window a question is asked about, in the form the tools expect.

    Keys a tool has never heard of -- the retrieval ``query``, a ``target_part`` the tool
    does not take -- are dropped here instead of turning the call into an argument error.
    """
    out: dict[str, Any] = {}
    for key in _SELECTION_KEYS:
        value = pair.get(key)
        if value not in (None, [], ()):
            out[key] = list(value) if isinstance(value, (list, tuple)) else value
    return out


def at_target(**pair: Any) -> dict[str, Any]:
    """The target part index n* required by the residual and attribution tools."""
    return {"target_part": pair["target_part"]} if pair.get("target_part") is not None else {}


def bind(step: int, key: str) -> dict[str, Any]:
    return {"$from": step, "key": key}


def _plan(intent: str, pair: dict[str, Any]) -> Plan:
    """Build one plan; ``pair`` carries the question's inspection selection."""
    if intent == "mean_deviation":
        return Plan(
            intent, "L1",
            [("rb_compute_average", select(**pair)), ],
            note="s_bar_k over the selected parts",
            required_outputs=["s_bar_k"],
        )
    if intent == "std_deviation":
        return Plan(
            intent, "L1",
            [("rb_compute_std_dev", select(**pair))],
            note="point-wise standard deviation of the per-surface deviation",
            required_outputs=["std_per_pair_in"],
        )
    if intent == "pathing":
        return Plan(
            intent, "L1",
            [("rb_compute_pathing_dev", select(**pair))],
            note="p_k = v_k / 2 from the RMVM path-tracking field",
            required_outputs=["p_pathing_in"],
        )
    if intent == "variability":
        return Plan(
            intent, "L2",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_process_variability", {**select(**pair),
                                                    "p_pathing_in": bind(1, "p_pathing_in")}),
            ],
            note="residual dispersion w_k^eps needs p_k first",
            required_outputs=["w_eps_in"],
        )
    if intent == "drift":
        return Plan(
            intent, "L2",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_wear_drift", {**select(**pair),
                                           "p_pathing_in": bind(1, "p_pathing_in")}),
            ],
            note="b_k and w_k^d",
            required_outputs=["b_drift_in_per_part", "w_drift_in"],
        )
    if intent == "residual":
        return Plan(
            intent, "L2",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_residual_systematic", {**select(**pair), **at_target(**pair),
                                                    "p_pathing_in": bind(1, "p_pathing_in")}),
            ],
            note="c_k and the residual at the target part",
            required_outputs=["c_baseline_in", "residual_systematic_in"],
        )
    if intent == "attribution":
        return Plan(
            intent, "L2",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_attribution_fractions", {**select(**pair), **at_target(**pair),
                                                      "p_pathing_in": bind(1, "p_pathing_in")}),
            ],
            note="phi^p, phi^c, phi^d from a single decomposition pass",
            required_outputs=["phi_pathing", "phi_compliance", "phi_drift"],
        )
    if intent == "compensation":
        return Plan(
            intent, "L3",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_wear_drift", {**select(**pair),
                                           "p_pathing_in": bind(1, "p_pathing_in")}),
                ("rb_compute_residual_systematic", {**select(**pair), **at_target(**pair),
                                                    "p_pathing_in": bind(1, "p_pathing_in")}),
                ("rb_compute_attribution_fractions", {**select(**pair), **at_target(**pair),
                                                      "p_pathing_in": bind(1, "p_pathing_in")}),
                ("rb_compute_pair_tool_comp", {
                    **select(**pair), **at_target(**pair), "source": "drift",
                    "w_drift_in": bind(2, "w_drift_in"),
                }),
            ],
            note="full Section 3.5 chain ending in radius/length offsets",
            required_outputs=["Trc_in", "Tlc_in"],
        )
    if intent == "risk_review":
        return Plan(
            intent, "L3",
            [
                ("kg_retrieve", {"query": _query(pair)}),
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_wear_drift", {**select(**pair),
                                            "p_pathing_in": bind(2, "p_pathing_in")}),
                ("rb_compute_attribution_fractions", {**select(**pair), **at_target(**pair),
                                                      "p_pathing_in": bind(2, "p_pathing_in")}),
                ("rb_compute_pair_tool_comp", {
                    **select(**pair), **at_target(**pair), "source": "drift",
                    "w_drift_in": bind(3, "w_drift_in"),
                }),
            ],
            note="literature bound first, then attribution, then bounded offsets",
            required_outputs=["Trc_in", "Tlc_in", "evidence_ids"],
        )
    if intent == "evidence":
        return Plan(
            intent, "L1",
            [("kg_retrieve", {"query": _query(pair)})],
            note="one retrieval context from G_t",
            required_outputs=["evidence_ids"],
        )
    if intent == "evidence_check":
        return Plan(
            intent, "L2",
            [
                ("kg_initial", {}),
                ("kg_retrieve", {"query": _query(pair)}),
            ],
            note="graph size first, then retrieval",
            required_outputs=["n_retrieved", "evidence_ids"],
        )
    if intent == "explain_with_kg":
        return Plan(
            intent, "L3",
            [
                ("rb_compute_pathing_dev", select(**pair)),
                ("rb_compute_residual_systematic", {**select(**pair), **at_target(**pair),
                                                    "p_pathing_in": bind(1, "p_pathing_in")}),
                ("kg_retrieve", {"query": _query(pair)}),
            ],
            note="number the claim, then ground it in the graph",
            required_outputs=["c_baseline_in", "evidence_ids"],
        )
    raise KeyError(f"no plan for intent {intent!r}")


def _query(pair: Mapping[str, Any]) -> str:
    """The retrieval question a KG call is issued with, defaulting to the paper's topic."""
    return str(pair.get("query") or "machining deviation compensation constraint")


INTENTS: tuple[str, ...] = (
    "mean_deviation", "std_deviation", "pathing", "variability", "drift", "residual",
    "attribution", "compensation", "risk_review", "evidence", "evidence_check",
    "explain_with_kg",
)

LEVEL_OF_INTENT = {
    "mean_deviation": "L1", "std_deviation": "L1", "pathing": "L1", "evidence": "L1",
    "variability": "L2", "drift": "L2", "residual": "L2", "attribution": "L2",
    "evidence_check": "L2",
    "compensation": "L3", "risk_review": "L3", "explain_with_kg": "L3",
}

_INTENT_HINTS: tuple[tuple[str, str], ...] = (
    ("risk_review", "risk"), ("risk_review", "safe"), ("risk_review", "hazard"),
    ("risk_review", "within"), ("risk_review", "风险"), ("risk_review", "安全"),
    ("compensation", "compensat"), ("compensation", "offset"), ("compensation", "radius"),
    ("compensation", "补偿"), ("compensation", "让刀"),
    ("evidence_check", "knowledge graph"), ("evidence_check", "how many triples"),
    ("evidence_check", "多少三元组"), ("evidence_check", "图谱规模"),
    # retrieval-only wording, ahead of the mixed "explain with a number" intent below: an
    # explanation *and cite the source* question is a Section 4.4.3 item, not an L3 chain
    ("evidence", "literature"), ("evidence", "best practice"), ("evidence", "recommend"),
    ("evidence", "tool life"), ("evidence", "coolant"), ("evidence", "wear mechanism"),
    ("evidence", "temperature"), ("evidence", "mechanism"), ("evidence", "cite the source"),
    ("evidence", "reported evidence"), ("evidence", "constraint"), ("evidence", "documented"),
    ("evidence", "summarise"),
    ("evidence", "文献"), ("evidence", "最佳实践"), ("evidence", "推荐"),
    ("evidence", "刀具寿命"), ("evidence", "冷却"), ("evidence", "温度"),
    ("evidence", "磨损机制"), ("evidence", "机制"), ("evidence", "引用来源"),
    ("evidence", "约束"), ("evidence", "资料"), ("evidence", "总结"),
    ("evidence", "依据"), ("evidence", "知识图谱"), ("evidence", "知识"),
    ("explain_with_kg", "explain"), ("explain_with_kg", "justify"), ("explain_with_kg", "why"),
    ("explain_with_kg", "解释"), ("explain_with_kg", "为什么"),
    ("attribution", "attribut"), ("attribution", "share"), ("attribution", "dominat"),
    ("attribution", "fraction"), ("attribution", "归因"), ("attribution", "占比"),
    ("residual", "residual"), ("residual", "残余"),
    ("variability", "variabilit"), ("variability", "dispersion"), ("variability", "repeatab"),
    ("variability", "scatter"), ("variability", "变异"), ("variability", "离散"),
    ("drift", "drift"), ("drift", "trend"), ("drift", "漂移"), ("drift", "趋势"),
    ("pathing", "pathing"), ("pathing", "toolpath"), ("pathing", "走刀"),
    ("std_deviation", "std"), ("std_deviation", "standard deviation"),
    ("std_deviation", "spread"), ("std_deviation", "deviation of"),
    ("std_deviation", "标准差"),
    ("mean_deviation", "average"), ("mean_deviation", "mean"),
    ("mean_deviation", "平均"),
)


def intent_for(instruction: str) -> str:
    """Map an instruction string onto a plan intent (used by pi_D and the AA).

    ``_INTENT_HINTS`` is ordered specific -> generic, so the first keyword that occurs
    decides the intent; counting matches instead lets a query that merely mentions the word
    "path" outrank the "attribute ... into pathing, compliance and drift" it is really asking.
    """
    text = instruction.lower()
    for intent, kw in _INTENT_HINTS:
        if kw in text:
            return intent
    return "mean_deviation"


def build_plan(instruction: str, *, pair_keys: Sequence[str] | None = None,
               parts: Sequence[int] | None = None, target_part: int | None = None,
               query: str | None = None, intent: str | None = None) -> Plan:
    intent = intent or intent_for(instruction)
    pair: dict[str, Any] = {}
    if pair_keys:
        pair["pair_keys"] = list(pair_keys)
    if parts:
        pair["parts"] = list(parts)
    if target_part is not None:
        pair["target_part"] = target_part
    if query:
        pair["query"] = query
    plan = _plan(intent, pair)
    if plan.level != LEVEL_OF_INTENT[intent]:  # pragma: no cover - consistency guard
        raise AssertionError(f"plan/level mismatch for {intent}")
    if plan.n_calls < LEVEL_MIN_CALLS[plan.level]:  # pragma: no cover - consistency guard
        raise AssertionError(f"{intent} has fewer calls than level {plan.level} requires")
    return plan


# --- argument binding ---------------------------------------------------------------
def resolve_args(args: dict[str, Any], results: dict[int, Any]) -> tuple[dict[str, Any], list[str]]:
    """Substitute ``{"$from": k, "key": "..."}`` bindings with step ``k``'s outputs."""
    out: dict[str, Any] = {}
    errors: list[str] = []
    for key, value in args.items():
        if isinstance(value, dict) and "$from" in value:
            step = int(value["$from"])
            name = str(value["key"])
            if step not in results:
                errors.append(f"argument {key!r} binds to step {step}, which has not run")
                continue
            produced = results[step]
            if name not in produced:
                errors.append(f"argument {key!r} binds to {name!r} of step {step}, "
                              f"which produced {sorted(produced)}")
                continue
            out[key] = produced[name]
        else:
            out[key] = value
    return out, errors


def plan_signature(plan: Plan) -> str:
    return " -> ".join(f"{i + 1}:{name}" for i, name in enumerate(plan.tools()))


def _describe(plan: Plan) -> str:  # pragma: no cover - debugging aid
    return f"[{plan.level}] {plan.intent}: {plan_signature(plan)}"
