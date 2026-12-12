"""Internal state ``s_t`` of Section 3.1.

"s_t contains references to loaded resources, cached intermediate results, and agent
invocation history."  Routing is evaluated on ``(q_t, s_t^p)`` where ``s_t^p = u_C(q_t, s_t)``
is the CA's preprocessing update.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .provenance import ProvenanceMap


@dataclass
class ResourceRef:
    kind: str                 # "dataset" | "toolpath" | "machine" | "simulation" | "summary"
    identifier: str
    payload: Any = None
    meta: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "identifier": self.identifier, "meta": self.meta}


@dataclass
class InvocationRecord:
    turn: int
    agent: str
    instruction: str
    ok: bool
    note: str = ""


@dataclass
class AuditEntry:
    turn: int
    actor: str
    event: str
    detail: dict[str, Any] = field(default_factory=dict)


@dataclass
class State:
    resources: dict[str, ResourceRef] = field(default_factory=dict)
    intermediates: dict[str, Any] = field(default_factory=dict)
    history: list[InvocationRecord] = field(default_factory=list)
    observations: dict[str, Any] = field(default_factory=dict)
    audit: list[AuditEntry] = field(default_factory=list)
    provenance: ProvenanceMap = field(default_factory=ProvenanceMap)
    critique_invocations: int = 0      # n_t of Section 3.4
    turn: int = 0

    # --- resources -------------------------------------------------------------
    def load(self, ref: ResourceRef) -> None:
        self.resources[ref.identifier] = ref

    def has_resource(self, identifier: str) -> bool:
        return identifier in self.resources

    def resource(self, identifier: str) -> ResourceRef | None:
        return self.resources.get(identifier)

    def resources_of_kind(self, kind: str) -> list[ResourceRef]:
        return [r for r in self.resources.values() if r.kind == kind]

    # --- intermediates ---------------------------------------------------------
    def cache(self, key: str, value: Any) -> None:
        self.intermediates[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self.intermediates.get(key, default)

    def has(self, key: str) -> bool:
        return key in self.intermediates

    # --- bookkeeping -----------------------------------------------------------
    def record(self, agent: str, instruction: str, ok: bool, note: str = "") -> None:
        self.history.append(
            InvocationRecord(turn=self.turn, agent=agent, instruction=instruction, ok=ok, note=note)
        )

    def log(self, actor: str, event: str, **detail: Any) -> None:
        self.audit.append(AuditEntry(turn=self.turn, actor=actor, event=event, detail=detail))

    def advance(self) -> "State":
        """Return the updated state ``s_t^+`` (a copy with the turn incremented).

        The provenance map is shared rather than copied: it accumulates across the turns
        of one query so the Critic can trace every number in the final recommendation.
        """
        nxt = State(
            resources=dict(self.resources),
            intermediates=dict(self.intermediates),
            history=list(self.history),
            observations=dict(self.observations),
            audit=list(self.audit),
            provenance=self.provenance,
            critique_invocations=self.critique_invocations,
            turn=self.turn + 1,
        )
        return nxt

    def summary(self) -> dict[str, Any]:
        """Compact view used by the router prompt: machine, toolpath, datasets, summaries."""
        return {
            "machine": self.observations.get("machine"),
            "toolpath": self.observations.get("toolpath"),
            "datasets": sorted(self.resources),
            "summaries": sorted(self.intermediates),
            "n_invocations": len(self.history),
        }
