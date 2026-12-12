"""Tool registry: the deterministic tool library ``T = {T_1, ..., T_M}`` of Section 3.2.

"Let T = {T_1, ..., T_M} be the tool library. The AA selects a finite tool-call sequence
tau_{1:K} = ((j_1, x_1), ..., (j_K, x_K)) and executes it to obtain outputs
z_k = T_{j_k}(x_k)."

Every executed call produces a :class:`ToolResult` whose named quantities are written into
the provenance map, which is what the Critic agent later uses to enforce
"tool-grounding completeness (every numeric quantity must map to an AA tool output
identifier)".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import pandas as pd

from ..constants import ALL_TOOLS, TOOL_CATEGORIES
from ..provenance import ProvenanceMap, make_output_ref
from ..state import State


@dataclass
class ToolResult:
    output_ref: str
    tool: str
    step: int
    values: dict[str, Any] = field(default_factory=dict)
    table: pd.DataFrame | None = None
    ok: bool = True
    error: str | None = None

    def scalar(self, name: str, default: Any = None) -> Any:
        return self.values.get(name, default)

    def as_dict(self) -> dict[str, Any]:
        return {
            "output_ref": self.output_ref,
            "tool": self.tool,
            "step": self.step,
            "ok": self.ok,
            "error": self.error,
            "value_keys": sorted(self.values),
            "n_rows": None if self.table is None else int(len(self.table)),
        }


@dataclass
class ToolSpec:
    name: str
    category: str
    description: str
    required_args: tuple[str, ...] = ()
    optional_args: dict[str, Any] = field(default_factory=dict)
    fn: Callable[..., ToolResult] | None = None

    def validate_args(self, args: dict[str, Any]) -> list[str]:
        errors = []
        for req in self.required_args:
            if req not in args or args[req] is None:
                errors.append(f"missing required argument '{req}'")
        for key in args:
            if key not in self.required_args and key not in self.optional_args:
                errors.append(f"unknown argument '{key}'")
        return errors


@dataclass
class ToolContext:
    """What a tool is allowed to touch: the loaded dataset, the graph, the config."""

    dataset: Any = None
    knowledge_graph: Any = None
    config: dict[str, Any] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)


class ToolRegistry:
    def __init__(self) -> None:
        self._specs: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        if spec.name in self._specs:
            raise ValueError(f"duplicate tool registration: {spec.name}")
        self._specs[spec.name] = spec

    def tool(self, fn: Callable[..., ToolResult], name: str, category: str, description: str,
             required_args: tuple[str, ...] = (), optional_args: dict[str, Any] | None = None):
        self.register(
            ToolSpec(
                name=name,
                category=category,
                description=description,
                required_args=required_args,
                optional_args=optional_args or {},
                fn=fn,
            )
        )
        return fn

    def __contains__(self, name: str) -> bool:
        return name in self._specs

    def get(self, name: str) -> ToolSpec:
        if name not in self._specs:
            raise KeyError(f"tool '{name}' is not in the library T")
        return self._specs[name]

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self._specs)

    def by_category(self, category: str) -> tuple[str, ...]:
        return tuple(n for n, s in self._specs.items() if s.category == category)

    def catalogue(self) -> pd.DataFrame:
        rows = [
            {"tool": s.name, "category": s.category, "description": s.description,
             "required_args": ", ".join(s.required_args)}
            for s in self._specs.values()
        ]
        return pd.DataFrame(rows)

    # --- execution ---------------------------------------------------------------
    def execute(
        self,
        name: str,
        args: dict[str, Any],
        ctx: ToolContext,
        state: State,
        step: int | None = None,
    ) -> ToolResult:
        """Run ``z_k = T_{j_k}(x_k)`` and record provenance."""
        step = state.turn if step is None else step
        spec = self.get(name)

        arg_errors = spec.validate_args(args)
        if arg_errors:
            return ToolResult(
                output_ref=make_output_ref(name, args, step),
                tool=name, step=step, ok=False, error="; ".join(arg_errors),
            )

        # None in an optional-args table means "not supplied", so it must never reach the
        # tool as a literal None -- the tools' own defaults only fire when the key is absent.
        merged = {k: v for k, v in {**spec.optional_args, **args}.items() if v is not None}
        try:
            result = spec.fn(merged, ctx, state)
        except Exception as exc:  # deterministic tools must not raise into the agent loop
            return ToolResult(
                output_ref=make_output_ref(name, args, step),
                tool=name, step=step, ok=False, error=f"{type(exc).__name__}: {exc}",
            )

        result.step = step
        if not result.output_ref:
            result.output_ref = make_output_ref(name, merged, step)

        for quantity, value in result.values.items():
            kind = "vector" if hasattr(value, "__len__") and not isinstance(value, str) else "scalar"
            state.cache(f"{result.output_ref}::{quantity}", value)
            state.provenance.add(
                quantity=f"{name}:{quantity}",
                value=value,
                output_ref=result.output_ref,
                tool=name,
                step=step,
                kind=kind,
            )
        return result


def default_registry(with_kg: bool = True) -> ToolRegistry:
    """Build the library of Table 2."""
    from . import compensation, decomposition, inspection, statistics  # noqa: F401

    reg = ToolRegistry()
    inspection.register(reg)
    statistics.register(reg)
    decomposition.register(reg)
    compensation.register(reg)
    if with_kg:
        from . import kg_tools

        kg_tools.register(reg)

    # the no-KG arm of protocol 3 deliberately withholds the retrieval category, so the
    # completeness check is against the library that arm is supposed to expose
    expected = set(ALL_TOOLS)
    if not with_kg:
        expected -= set(TOOL_CATEGORIES["knowledge_retrieval"])
    missing = expected - set(reg.names)
    if missing:
        raise RuntimeError(f"Table 2 tools not implemented: {sorted(missing)}")
    return reg
