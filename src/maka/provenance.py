"""Provenance map (Section 3.2).

``y_t^A`` carries "(i) a list of tool calls with arguments, (ii) tool outputs, and
(iii) a provenance map that assigns each reported scalar or vector quantity to a
specific tool output identifier."  The Critic agent (Section 3.4) verifies that every
numeric quantity in the final recommendation can be traced to this map.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Iterable


def _digest(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha1(blob).hexdigest()[:12]


@dataclass
class ToolCall:
    """One entry of the finite tool-call sequence tau_{1:K} = ((j_1,x_1),...,(j_K,x_K))."""

    step: int
    tool: str                      # j_k, an element of T = {T_1,...,T_M}
    args: dict[str, Any]           # x_k
    output_ref: str                # identifier of z_k = T_{j_k}(x_k)
    state_reads: tuple[str, ...] = ()   # intermediate ids consumed from s_t
    ok: bool = True
    error: str | None = None


@dataclass
class ProvenanceRecord:
    quantity: str            # name of the reported scalar/vector quantity
    value: Any
    output_ref: str          # tool output identifier this quantity traces to
    tool: str
    step: int
    kind: str = "scalar"     # "scalar" | "vector" | "table"


@dataclass
class ProvenanceMap:
    records: dict[str, ProvenanceRecord] = field(default_factory=dict)

    def add(
        self,
        quantity: str,
        value: Any,
        output_ref: str,
        tool: str,
        step: int,
        kind: str = "scalar",
    ) -> None:
        self.records[quantity] = ProvenanceRecord(
            quantity=quantity, value=value, output_ref=output_ref, tool=tool, step=step, kind=kind
        )

    def trace(self, quantity: str) -> ProvenanceRecord | None:
        return self.records.get(quantity)

    def is_grounded(self, quantity: str) -> bool:
        rec = self.records.get(quantity)
        return rec is not None and bool(rec.output_ref)

    def ungrounded(self, quantities: Iterable[str]) -> list[str]:
        return [q for q in quantities if not self.is_grounded(q)]

    def __len__(self) -> int:
        return len(self.records)

    def to_dict(self) -> dict[str, Any]:
        return {k: vars(v) for k, v in self.records.items()}


def make_output_ref(tool: str, args: dict[str, Any], step: int) -> str:
    """Deterministic tool-output identifier: ``<tool>#<step>:<digest>``."""
    return f"{tool}#{step}:{_digest(args)}"
