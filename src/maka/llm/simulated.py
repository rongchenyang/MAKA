"""Track B: the deterministic simulated backend.

The reproduction has to run the four-agent loop, the three evaluation protocols of
Section 4.4 and every figure without a GPU.  This module plays the part of the language
model: it reads the ``<task_json>`` specification embedded in the prompt, produces exactly
the response format a real model is asked for, and injects the *kinds* of defect the paper
observes (wrong tool identifier, missing argument, misordered dependency, ungrounded
number) with probabilities taken from the model profile.

Two parameters carry the whole capability model, and both are mechanistic rather than
outcome-shaped:

``r_step``   P(a single tool call is emitted with the correct identifier and valid args)
``o_chain``  P(the dependency ordering is emitted correctly for one extra step

Everything else -- routing mistakes, critic detection and false-flag rates, repair
success -- is a labelled assumption in ``configs/model_profiles.yaml``.

Randomness is keyed by ``sha1(seed | task)`` instead of a global counter, so the same task
always yields the same draw no matter what ran before it.  Every draw is echoed in
``LLMResponse.draws`` for auditing.
"""

from __future__ import annotations

import hashlib
import json
import random
from typing import Any, Sequence

from ..config import get_config, load_model_profiles
from ..constants import ALL_TOOLS, TOOL_CATEGORIES
from ..schema import deterministic_route
from .base import ChatMessage, LLMResponse, read_task

DEFAULT_PROFILE = "GPT-OSS-20b"


def _defaults() -> dict[str, float]:
    return dict(load_model_profiles().get("defaults", {}))


def profile_parameters(profile: str | None) -> dict[str, float]:
    """Mechanistic parameters of a named model, falling back to the shared defaults.

    For the six benchmarked models ``r_step`` and ``o_chain`` are replaced by the closed-form
    fit of :mod:`maka.benchmark.calibration`, which inverts them from the paper's reported
    *single-shot* L1 and L2 rates only; everything the loop then produces at L3 is
    out-of-sample.
    """
    if not profile:
        return _defaults()
    params = {**_defaults(),
              **{k: v for k, v in load_model_profiles()["models"].get(profile, {}).items()
                 if isinstance(v, (int, float))}}
    from ..benchmark.calibration import params_for

    params.update(params_for(profile))
    return params


class SimulatedLLM:
    name = "simulated"

    def __init__(self, profile: str | None = None, model: str | None = None,
                 seed: int | None = None, params: dict[str, float] | None = None) -> None:
        profiles = load_model_profiles()
        self.profile = profile or DEFAULT_PROFILE
        self.model = model or self.profile
        self.seed = int(get_config()["benchmark"]["seed"]) if seed is None else int(seed)
        self.params = {**profile_parameters(self.profile), **(params or {})}

    # --- plumbing ----------------------------------------------------------------
    def _rng(self, task: dict[str, Any]) -> tuple[random.Random, dict[str, float]]:
        digest = hashlib.sha1(
            json.dumps(task, sort_keys=True, ensure_ascii=False, default=str).encode()
        ).hexdigest()
        return random.Random(f"{self.seed}|{digest}"), {"task_digest": digest[:12]}

    def _p(self, key: str, default: float = 0.0) -> float:
        value = self.params.get(key, default)
        return default if value is None else float(value)

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        try:
            task = read_task(messages[-1].content)
        except ValueError:
            # Dify appends the memory query template as a trailing user message;
            # scan all messages from the end for the <task_json> block instead
            for m in reversed(messages):
                try:
                    task = read_task(m.content)
                    break
                except ValueError:
                    continue
            else:
                raise ValueError("prompt carries no <task_json> specification")
        kind = task.get("kind", "answer")
        handler = getattr(self, f"_task_{kind}", None)
        if handler is None:
            raise ValueError(f"simulated backend has no handler for task kind {kind!r}")
        rng, draws = self._rng(task)
        payload = handler(task, rng)
        draws = {**draws, **payload.pop("_draws", {})}
        text = payload.pop("_text", None) or json.dumps(payload, ensure_ascii=False, indent=2)
        return LLMResponse(text=text, model=f"simulated:{self.model}", latency_s=0.0,
                           payload=payload, draws=draws)

    # --- step 1: routing ---------------------------------------------------------
    def _task_route(self, task: dict[str, Any], rng: random.Random) -> dict[str, Any]:
        route = deterministic_route(task["query"], task.get("state_summary", {}))
        draw = rng.random()
        misroute = draw < self._p("routing_error")
        if misroute:
            other = ("knowledge_graph" if route["agent_id"] == "analysis" else "analysis")
            route = dict(route, agent_id=other,
                         tool_categories=(["knowledge_retrieval"] if other == "knowledge_graph"
                                          else ["statistics_indexing"]))
        route["_valid"] = True
        route["_draws"] = {"routing_draw": round(draw, 6), "misrouted": misroute}
        return route

    # --- step 3/5: tool-call sequence --------------------------------------------
    def _task_plan(self, task: dict[str, Any], rng: random.Random) -> dict[str, Any]:
        gold = [tuple(c) for c in task["gold_calls"]]
        mode = task.get("mode", "maka")
        draws: dict[str, Any] = {}

        if task.get("repair_of"):
            calls, draws = self._repair(gold, task["repair_of"], rng)
            return {"calls": [[name, args] for name, args in calls],
                    "_draws": draws, "_text": _plan_text(calls)}

        if mode == "single_shot":
            # no orchestration: the model has to emit the whole chain in one go
            calls, step_fail = self._corrupt_steps(gold, rng)
            order_fail = self._maybe_misorder(calls, len(gold), rng)
            draws["r_step_failures"] = step_fail
            draws["chain_order_failed"] = order_fail
        else:
            calls, step_fail = self._corrupt_steps(gold, rng)
            draws["r_step_failures"] = step_fail

        draws["plan_draw"] = round(rng.random(), 6)
        return {"calls": [[name, args] for name, args in calls],
                "_draws": draws, "_text": _plan_text(calls)}

    def _repair(self, gold: Sequence[tuple[str, dict[str, Any]]], prior: Sequence[Any],
                rng: random.Random) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, Any]]:
        """Re-issue only the positions the CRA flagged (Equation 2's ``revise``).

        Section 4.4.2 re-runs a *flagged candidate*, so the audited sequence is the starting
        point: positions that already reproduce the plan are kept verbatim, a mislabelled
        identifier is re-emitted as the plan call it displaced, and a dropped call is spliced
        back at its plan position -- each of those with probability ``repair_success``.
        Redrawing the whole chain instead would let a repair damage calls the critic never
        complained about, which is not what the paper measures.
        """
        calls = [(_call_name(c), _call_args(c)) for c in prior]
        plan_of: list[int | None] = []
        taken: set[int] = set()
        for name, _ in calls:
            gi = next((g for g, (gname, _) in enumerate(gold)
                       if g not in taken and gname == name), None)
            if gi is not None:
                taken.add(gi)
            plan_of.append(gi)

        mislabelled = [i for i, gi in enumerate(plan_of) if gi is None]
        missing = [g for g in range(len(gold)) if g not in taken]
        p = self._p("repair_success", 0.8)

        # a mislabelled call is corrected onto the plan call whose position it occupies
        fixed: dict[int, int | None] = {}
        for i in mislabelled:
            if rng.random() >= p:
                continue
            fixed[i] = missing.pop(0) if missing else None
        # a plan call the candidate never emitted is re-inserted, positionally
        dropped = list(missing)
        reinserted = {g for g in dropped if rng.random() < p}

        seq: list[tuple[str, dict[str, Any]]] = []
        placed: set[int] = set()
        for i in range(len(calls)):
            gi = fixed.get(i, plan_of[i])
            if i in fixed and fixed[i] is None:
                continue                      # spurious call, deleted by the re-issue
            if gi is not None:
                for g in sorted(reinserted - placed):
                    if g < gi:
                        seq.append((gold[g][0], dict(gold[g][1] or {})))
                        placed.add(g)
            if i in fixed:
                g = fixed[i]
                seq.append((gold[g][0], dict(gold[g][1] or {})))
            else:
                seq.append(calls[i])
        for g in sorted(reinserted - placed):
            seq.append((gold[g][0], dict(gold[g][1] or {})))

        return seq, {
            "flagged_positions": len(mislabelled) + len(dropped),
            "corrected": sum(1 for v in fixed.values() if v is not None),
            "deleted": sum(1 for v in fixed.values() if v is None),
            "reinserted": len(placed),
            "unrepaired": (len(mislabelled) - len(fixed)) + (len(dropped) - len(placed)),
        }

    def _corrupt_steps(self, gold: Sequence[tuple[str, dict[str, Any]]],
                       rng: random.Random) -> tuple[list[tuple[str, dict[str, Any]]], list[int]]:
        calls = [(name, dict(args)) for name, args in gold]
        failures: list[int] = []
        for i, (name, args) in enumerate(calls):
            if rng.random() >= self._p("r_step"):
                failures.append(i)
                calls[i] = self._corrupt_call(name, args, rng)
        return calls, failures

    def _corrupt_call(self, name: str, args: dict[str, Any],
                      rng: random.Random) -> tuple[str, dict[str, Any]]:
        kind = rng.choice(("tool_id", "drop_arg", "bad_value"))
        if kind == "drop_arg" and args:
            key = rng.choice(sorted(args))
            return name, {k: v for k, v in args.items() if k != key}
        if kind == "bad_value":
            return name, {**args, "pair_keys": ["99+114"]}
        # a substitution that happens to land back on the same tool would not be a defect
        candidates = [t for t in _by_category(name) if t != name] or [t for t in ALL_TOOLS
                                                                      if t != name]
        return rng.choice(candidates), dict(args)

    def _maybe_misorder(self, calls: list[tuple[str, dict[str, Any]]], n: int,
                        rng: random.Random) -> bool:
        """Break the dependency order with probability ``1 - o_chain`` per extra step."""
        for step in range(1, n):
            if rng.random() < self._p("o_chain", 1.0):
                continue
            # move this step before one of the steps that produces its bindings
            for j in range(step):
                dependent = any(isinstance(v, dict) and v.get("$from") == j + 1
                                for v in calls[step][1].values())
                if dependent:
                    calls.insert(j, calls.pop(step))
                    return True
        return False

    # --- step 6/8: the answer ----------------------------------------------------
    def _task_answer(self, task: dict[str, Any], rng: random.Random) -> dict[str, Any]:
        """Cite computed quantities, dropping or inventing numbers at the profiled rate."""
        required = list(task.get("required_outputs", []))
        computed = task.get("computed", {})
        claims = [str(c) for c in (task.get("claims") or [])]
        ids = list(task.get("evidence_ids") or [])
        cited, missing, invented = [], [], []
        for key in required:
            if key in computed and rng.random() < self._p("r_step", 1.0):
                cited.append(key)
            elif key in computed:
                missing.append(key)
            else:
                invented.append(key)
        if invented:
            # an ungrounded number: asserted without ever coming from a tool
            cited.extend(invented)
        literature, cited_ids = [], []
        if claims:
            # either the CA backs its literature sentences with the triples it retrieved,
            # or it asserts them bare -- check (iii) of Section 3.4 tells those apart
            literature = claims[:3]
            if rng.random() < self._p("r_step", 1.0):
                cited_ids = ids
        text = _answer_text(task.get("question", ""), cited, computed, missing, literature)
        return {
            "answer": text,
            "cited_outputs": cited,
            "missing_outputs": missing,
            "ungrounded_claims": [k for k in cited if k not in computed],
            "literature_claims": literature,
            "cited_evidence_ids": cited_ids,
            "evidence_ids": cited_ids,
            "_draws": {"cited": len(cited), "missing": len(missing),
                       "literature_cited": bool(cited_ids)},
            "_text": text,
        }

    # --- protocol 3: answering from parametric memory only ------------------------
    def _task_prior(self, task: dict[str, Any], rng: random.Random) -> dict[str, Any]:
        """No ``c_t`` is available, so every sentence comes out of the model's own memory.

        Each fact is recalled correctly with probability ``kg_prior_hit``; otherwise the
        same slot is filled by a plausible but unsupported variant.  This is what makes the
        no-KG arm of Section 4.4.3 measurable instead of a constant.
        """
        hit = self._p("kg_prior_hit", 0.35)
        sentences: list[str] = []
        for correct, unsupported in zip(task.get("facts", []), task.get("variants", [])):
            sentences.append(correct if rng.random() < hit else unsupported)
        text = "\n".join(f"- {s}" for s in sentences) or "(no recollection)"
        return {
            "answer": text,
            "sentences": sentences,
            "cited_outputs": [],
            "missing_outputs": [],
            "ungrounded_claims": [],
            "literature_claims": sentences,
            "cited_evidence_ids": [],
            "_text": text,
            "_draws": {"prior_hits": sum(1 for s in sentences if s in set(task.get("facts", [])))},
        }

    # --- step 7: the critic ------------------------------------------------------
    def _task_critique(self, task: dict[str, Any], rng: random.Random) -> dict[str, Any]:
        """Apply the four Section 3.4 checks, then pass or miss them at the profiled rates."""
        issues = list(task.get("detected_issues", []))
        degraded = bool(task.get("candidate_degraded"))
        draw = rng.random()
        if degraded:
            flagged = draw < self._p("critic_detection")
        else:
            flagged = draw < self._p("critic_false_flag")
            if flagged:
                issues = ["intent alignment: instruction restated with a narrower selection "
                          "than the user asked for"]
        if not flagged:
            issues = []

        n_revise = int(task.get("n_revise", 0))
        budget = int(task.get("critique_budget_L", 4))
        if not issues:
            decision = "accept"
        elif n_revise >= budget:
            decision = "escalate"
        else:
            decision = "revise"
        return {
            "decision": decision,
            "issues": issues,
            "n_revise": n_revise,
            "budget_remaining": max(0, budget - n_revise),
            "_draws": {"critic_draw": round(draw, 6), "flagged": flagged,
                       "ground_truth_degraded": degraded},
            "_text": _critic_text(decision, issues),
        }


# --- helpers ------------------------------------------------------------------------
_CATEGORY_OF = {tool: category for category, tools in TOOL_CATEGORIES.items() for tool in tools}


def _call_name(call: Any) -> str:
    if isinstance(call, dict):
        return str(call.get("tool", ""))
    return str(call[0]) if call else ""


def _call_args(call: Any) -> dict[str, Any]:
    args = call.get("args") if isinstance(call, dict) else (call[1] if len(call) > 1 else None)
    return dict(args or {})


def _plan_text(calls: Sequence[tuple[str, dict[str, Any]]]) -> str:
    return ("Selected tool-call sequence:\n"
            + "\n".join(f"{i + 1}. {n}({json.dumps(a, default=str, sort_keys=True)})"
                        for i, (n, a) in enumerate(calls)))


def _by_category(name: str) -> tuple[str, ...]:
    return TOOL_CATEGORIES.get(_CATEGORY_OF.get(name, ""), ())


def _fmt(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_fmt(v) for v in value[:3]) + (", ...]" if len(value) > 3 else "]")
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _answer_text(question: str, cited: Sequence[str], computed: dict[str, Any],
                 missing: Sequence[str], literature: Sequence[str] = ()) -> str:
    lines = [f"Answer to: {question}", ""]
    for key in cited:
        if key in computed:
            lines.append(f"- {key} = {_fmt(computed[key])}")
        else:
            lines.append(f"- {key} = 0.0 (stated from model prior, no tool output)")
    for sentence in literature:
        lines.append(f"- from G_t: {sentence}")
    if missing:
        lines.append("")
        lines.append(f"Not reported: {', '.join(missing)}")
    return "\n".join(lines)


def _critic_text(decision: str, issues: Sequence[str]) -> str:
    if not issues:
        return f"{decision}: all four checks passed."
    return decision + ":\n" + "\n".join(f"- {i}" for i in issues)
