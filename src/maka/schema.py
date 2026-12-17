"""Schema validation for the Central agent router output (Section 3.1).

"A JSON-schema validator defines the condition under which the output is considered
valid. If validation fails, the CA falls back to a deterministic heuristic pi_D based
on task keywords and available resources."

The validator is hand-rolled (a small declarative subset) so the reproduction has no
extra dependency and the accepted/failed decision is fully inspectable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .constants import AGENT_ANALYSIS, AGENT_IDS, AGENT_KNOWLEDGE, TOOL_CATEGORIES

# --- the router contract -----------------------------------------------------------
ROUTER_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["agent_id", "instruction", "references", "tool_categories"],
    "properties": {
        "agent_id": {"type": "string", "enum": list(AGENT_IDS)},
        "instruction": {"type": "string", "min_len": 1},
        "references": {
            "type": "object",
            "required": ["files", "part_indices", "tool_ids"],
            "properties": {
                "files": {"type": "array", "items": {"type": "string"}},
                "part_indices": {"type": "array", "items": {"type": "integer"}},
                "tool_ids": {"type": "array", "items": {"type": "string"}},
            },
        },
        "tool_categories": {"type": "array", "items": {"type": "string", "enum": list(TOOL_CATEGORIES)}},
        "condition": {"type": "string"},   # "an explicit list of the condition under which
                                           # the output is considered valid"
    },
}

ROUTER_JSON = """{
  "agent_id": "analysis" | "knowledge_graph",
  "instruction": "<normalized instruction string>",
  "references": {
    "files": ["<path>", ...],
    "part_indices": [<int>, ...],
    "tool_ids": ["<tool identifier>", ...]
  },
  "tool_categories": ["<one of: %s>", ...],
  "condition": "<when is this output considered valid>"
}""" % ", ".join(TOOL_CATEGORIES)


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.ok


def _check_type(value: Any, spec: dict[str, Any], path: str, errors: list[str]) -> None:
    expected = spec.get("type")
    if expected == "object":
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object, got {type(value).__name__}")
            return
        for req in spec.get("required", []):
            if req not in value:
                errors.append(f"{path}.{req}: missing required key")
        for key, sub in spec.get("properties", {}).items():
            if key in value:
                _check_type(value[key], sub, f"{path}.{key}", errors)
    elif expected == "array":
        if not isinstance(value, list):
            errors.append(f"{path}: expected array, got {type(value).__name__}")
            return
        if spec.get("non_empty") and not value:
            errors.append(f"{path}: array must be non-empty")
        sub = spec.get("items")
        if sub:
            for i, item in enumerate(value):
                _check_type(item, sub, f"{path}[{i}]", errors)
    elif expected == "string":
        if not isinstance(value, str):
            errors.append(f"{path}: expected string, got {type(value).__name__}")
            return
        if spec.get("min_len") and len(value) < spec["min_len"]:
            errors.append(f"{path}: string shorter than {spec['min_len']}")
        if "enum" in spec and value not in spec["enum"]:
            errors.append(f"{path}: {value!r} not in {spec['enum']}")
    elif expected == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            errors.append(f"{path}: expected integer, got {type(value).__name__}")


def validate(payload: Any, schema: dict[str, Any]) -> ValidationResult:
    errors: list[str] = []
    _check_type(payload, schema, "$", errors)
    return ValidationResult(ok=not errors, errors=errors)


def validate_router_output(payload: Any) -> ValidationResult:
    """Validate the router JSON, including the semantic checks the schema cannot express."""
    res = validate(payload, ROUTER_SCHEMA)
    if not res.ok:
        return res
    refs = payload["references"]
    for tid in refs.get("tool_ids", []):
        if tid not in _ALL_TOOLS:
            return ValidationResult(False, [f"$.references.tool_ids: unknown tool {tid!r}"])
    for cat in payload.get("tool_categories", []):
        if cat not in TOOL_CATEGORIES:
            return ValidationResult(False, [f"$.tool_categories: unknown category {cat!r}"])
    if payload["agent_id"] == AGENT_KNOWLEDGE and not payload.get("tool_categories"):
        return ValidationResult(False, ["knowledge_graph routing must request a tool category"])
    return ValidationResult(True)


_ALL_TOOLS = frozenset(name for names in TOOL_CATEGORIES.values() for name in names)


# --- deterministic fallback heuristic pi_D -----------------------------------------
# "the CA falls back to a deterministic heuristic pi_D based on task keywords and
#  available resources"
_ANALYSIS_KEYWORDS = (
    "deviation", "inspection", "compensation", "wear", "drift", "variance", "variability",
    "offset", "tool path", "toolpath", "pair", "spanwise", "level", "deflection", "pathing",
    "residual", "statistics", "average", "std", "radius", "length",
    "偏差", "检测", "补偿", "磨损", "漂移", "方差", "变异", "偏移", "刀轨", "配对",
    "统计", "平均", "标准差", "半径", "长度", "计算",
)
_KG_KEYWORDS = (
    "why", "cause", "mechanism", "constraint", "best practice", "recommend", "literature",
    "tool life", "coolant", "temperature", "roughness", "surface finish", "rake",
    "documentation", "explain", "knowledge", "rule", "limit",
    "为什么", "原因", "机制", "约束", "最佳实践", "推荐", "文献", "刀具寿命", "冷却",
    "温度", "粗糙度", "表面质量", "前角", "资料", "解释", "知识", "规则", "限制", "依据",
)


def deterministic_route(query: str, state_summary: dict[str, Any]) -> dict[str, Any]:
    """``pi_D``: keyword/resource driven routing that always yields a schema-valid object.

    Three tests, in order.  The *available resources* decide first: with no dataset loaded
    there is nothing for the AA to compute, so retrieval is the only path.  Then the plan the
    keywords imply decides who can do the work: a sequence the KGA's own ``R_K`` call cannot
    execute belongs to the AA, one answered by retrieval alone belongs to the KGA.  Keyword
    votes are left for the queries that ask for a number *and* a citation, which need both.
    """
    from .constants import KG_PATH_TOOLS
    from .planning import build_plan, intent_for

    text = query.lower()
    kg_score = sum(1 for kw in _KG_KEYWORDS if kw in text)
    aa_score = sum(1 for kw in _ANALYSIS_KEYWORDS if kw in text)
    has_dataset = bool(state_summary.get("datasets"))

    plan_tools = set(build_plan(query, intent=intent_for(query)).tools())
    needs_analysis = bool(plan_tools - KG_PATH_TOOLS)

    if not has_dataset or not needs_analysis:
        agent, cats = AGENT_KNOWLEDGE, ["knowledge_retrieval"]
        instr = f"Retrieve evidence-linked machining constraints and best practices for: {query}"
    elif aa_score >= kg_score:
        agent, cats = AGENT_ANALYSIS, ["statistics_indexing", "drift_variability_proxies"]
        instr = f"Compute deviation components and compensation values for: {query}"
    else:
        # numbers plus grounding: the AA plans the sequence, the KGA supplies c_t for it
        agent, cats = AGENT_ANALYSIS, ["statistics_indexing", "knowledge_retrieval"]
        instr = f"Compute the requested quantities for: {query}, grounded in retrieved evidence"

    return {
        "agent_id": agent,
        "instruction": instr,
        "references": {"files": [], "part_indices": [], "tool_ids": []},
        "tool_categories": cats,
        "condition": "all reported numbers trace to a tool output identifier",
        "_source": "pi_D",
    }
