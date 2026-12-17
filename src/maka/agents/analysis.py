"""Analysis agent -- Section 3.2.

"Let ``T = {T_1, ..., T_M}`` be the tool library. The AA selects a finite tool-call
sequence ``tau_{1:K} = ((j_1, x_1), ..., (j_K, x_K))`` and executes it to obtain outputs
``z_k = T_{j_k}(x_k)``."

The sequence is then summarised into the structured result ``y_t^A``, whose numeric fields
are all registered in the provenance map built by :class:`maka.tools.registry.ToolRegistry`
during execution.  That map is what the Critic agent later interrogates.

Track note: with :class:`maka.llm.simulated.SimulatedLLM` the planner in
:mod:`maka.planning` supplies the sequence a perfect model would emit and the backend
injects profiled defects into it; with :class:`maka.llm.openai_compat.OpenAICompatLLM` the
model writes ``tau_{1:K}`` itself from the same prompt and the same catalogue.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping

from ..llm.base import LLMBackend, as_messages, msg, render_task
from ..planning import Plan, build_plan, plan_signature, resolve_args
from ..tools.registry import ToolContext, ToolRegistry
from ..state import State

_SYSTEM = (
    "You are the analysis agent of MAKA. You emit a tool-call sequence and nothing else: "
    "no machining conclusions, no prose outside the JSON. Each call is "
    "[tool_identifier, arguments]. Bind an argument to an earlier output with "
    '{"$from": <step>, "key": "<output name>"}. '
    "Selection keys such as 2+17 are opaque pair keys, not arithmetic expressions or "
    "part indices: pass them as pair_keys and never convert them into parts."
)

_USER = """Normalised instruction:
{instruction}

Resolved selection (use these exact values; pair keys like 2+17 are opaque keys):
{selection}

Tool library T (identifier -- category -- description):
{catalogue}

Executed so far in this query:
{history}

Sequence the critic rejected, to repair in place:
{rejected}

Reply with JSON: {{"calls": [[tool_identifier, arguments], ...]}}
"""


@dataclass
class StepRecord:
    step: int
    tool: str
    args: dict[str, Any]
    ok: bool
    output_ref: str = ""
    error: str | None = None
    value_keys: list[str] = field(default_factory=list)
    n_rows: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {"step": self.step, "tool": self.tool, "ok": self.ok,
                "output_ref": self.output_ref, "error": self.error,
                "value_keys": self.value_keys, "n_rows": self.n_rows}


@dataclass
class AnalysisResult:
    plan: Plan
    steps: list[StepRecord]
    outputs: dict[str, Any]
    provenance_refs: list[str]
    failed_steps: list[StepRecord] = field(default_factory=list)
    binding_errors: list[str] = field(default_factory=list)
    raw_calls: list[list[Any]] = field(default_factory=list)

    @property
    def n_calls(self) -> int:
        return len(self.steps)

    @property
    def ok(self) -> bool:
        return not self.failed_steps and not self.binding_errors

    def signature(self) -> str:
        return plan_signature(self.plan)

    def as_dict(self) -> dict[str, Any]:
        return {
            "intent": self.plan.intent,
            "level": self.plan.level,
            "n_calls": self.n_calls,
            "steps": [s.as_dict() for s in self.steps],
            "binding_errors": self.binding_errors,
            "output_keys": sorted(self.outputs),
            "provenance_refs": self.provenance_refs,
        }


class AnalysisAgent:
    def __init__(self, llm: LLMBackend, registry: ToolRegistry, ctx: ToolContext,
                 config: dict[str, Any] | None = None) -> None:
        self.llm = llm
        self.registry = registry
        self.ctx = ctx
        self.config = config or {}

    def run(self, instruction: str, state: State, *, mode: str = "maka",
            plan: Plan | None = None, attempt: int = 0,
            injected_calls: list[list[Any]] | None = None,
            prior_calls: list[Any] | None = None,
            **selection: Any) -> AnalysisResult:
        """Select and execute ``tau_{1:K}`` for one routed instruction.

        ``injected_calls`` is the benchmark hook of Section 4.4.2: it stands in for a
        sequence a model really emitted -- typically a degraded one -- so the critic's
        recovery behaviour can be measured against a known defect.  ``prior_calls`` is the
        candidate the CRA rejected on the previous turn; with it the re-selection repairs
        that candidate instead of starting over.
        """
        plan = plan or build_plan(instruction, **selection)
        calls = injected_calls if injected_calls is not None else self.select(
            instruction, plan, state, mode=mode, attempt=attempt, prior_calls=prior_calls)
        return self.execute(calls, plan, state)

    # --- selection -----------------------------------------------------------------
    def select(self, instruction: str, plan: Plan, state: State, *,
               mode: str = "maka", attempt: int = 0,
               prior_calls: list[Any] | None = None) -> list[list[Any]]:
        task = {
            "kind": "plan",
            "gold_calls": plan.as_list(),
            "mode": mode,
            "level": plan.level,
            "attempt": attempt,
        }
        if prior_calls:
            # step 7 returned ``revise``: the rejected candidate is part of the context of
            # the revised instruction, so the AA repairs it rather than forgetting it
            task["repair_of"] = [list(call) if isinstance(call, (list, tuple)) else call
                                 for call in prior_calls]
        executed = _history(state)
        selection: dict[str, Any] = {}
        for _, args in plan.calls:
            for key in ("pair_keys", "parts", "target_part", "query"):
                if key in args and key not in selection:
                    selection[key] = args[key]
        response = self.llm.complete(as_messages([
            msg("system", _SYSTEM),
            msg("user", _USER.format(
                instruction=instruction,
                selection=json.dumps(selection, ensure_ascii=False)
                if selection else "(none)",
                catalogue=self.registry.catalogue().to_string(index=False),
                history=json.dumps(executed) if executed else "(none)",
                rejected=json.dumps(task["repair_of"]) if prior_calls else "(none)",
            ) + render_task(task)),
        ]))
        payload = response.json()
        calls = payload.get("calls")
        if not isinstance(calls, list) or not calls:
            # an empty or malformed selection still has to be a finite sequence
            calls = plan.as_list()
        return calls

    # --- execution -------------------------------------------------------------------
    def execute(self, calls: list[list[Any]], plan: Plan, state: State) -> AnalysisResult:
        steps: list[StepRecord] = []
        results: dict[int, Mapping[str, Any]] = {}
        outputs: dict[str, Any] = {}
        refs: list[str] = []
        binding_errors: list[str] = []

        for i, call in enumerate(calls, start=1):
            tool, args = _unpack(call)
            resolved, errors = resolve_args(args, results)
            if errors:
                binding_errors.extend(f"step {i}: {e}" for e in errors)
                steps.append(StepRecord(step=i, tool=tool, args=args, ok=False,
                                        error="; ".join(errors)))
                state.record("analysis", f"{tool} (unbound)", ok=False, note="binding failed")
                continue

            result = self.registry.execute(tool, resolved, self.ctx, state, step=i)
            record = StepRecord(
                step=i, tool=tool, args=resolved, ok=result.ok,
                output_ref=result.output_ref, error=result.error,
                value_keys=sorted(result.values),
                n_rows=None if result.table is None else int(len(result.table)),
            )
            steps.append(record)
            state.record("analysis", f"{tool} -> {result.output_ref}", ok=result.ok,
                         note="" if result.ok else str(result.error))
            if not result.ok:
                continue
            results[i] = result.values
            refs.append(result.output_ref)
            for key, value in result.values.items():
                outputs[key] = value          # later steps overwrite earlier ones, by design
            state.log("analysis", "tool.executed", step=i, tool=tool,
                      output_ref=result.output_ref, n_values=len(result.values))

        failed = [s for s in steps if not s.ok]
        return AnalysisResult(
            plan=plan, steps=steps, outputs=outputs, provenance_refs=refs,
            failed_steps=failed, binding_errors=binding_errors, raw_calls=calls,
        )


def _unpack(call: Any) -> tuple[str, dict[str, Any]]:
    if isinstance(call, dict):
        return str(call.get("tool", "")), dict(call.get("args") or {})
    if isinstance(call, (list, tuple)) and call:
        tool = str(call[0])
        args = dict(call[1]) if len(call) > 1 and call[1] else {}
        return tool, args
    raise ValueError(f"malformed tool call: {call!r}")


def _history(state: State) -> list[str]:
    """Tool invocations already recorded earlier in this query (step 5 of Figure 1)."""
    return [f"{e.detail['step']}:{e.detail['tool']}" for e in state.audit
            if e.actor == "analysis" and e.event == "tool.executed"]
