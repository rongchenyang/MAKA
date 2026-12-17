"""LLM backend contract shared by the two tracks of the reproduction.

Track A -- :mod:`maka.llm.openai_compat` talks to a real OpenAI-compatible server
(LM Studio in Section 4.3/4.4).

Track B -- :mod:`maka.llm.simulated` is a deterministic stand-in with the *same* request
and response contract, calibrated to the paper's reported statistics.  It lets every agent,
every benchmark and every figure run without a GPU, while keeping the numbers it produces
inspectable: each response records the random draw that generated it.

Both tracks exchange the same message list and the same JSON payloads, so an agent written
against one works unchanged against the other.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Protocol, Sequence

TASK_OPEN = "<task_json>"
TASK_CLOSE = "</task_json>"
_TASK_RE = re.compile(re.escape(TASK_OPEN) + r"\s*(\{.*?\})\s*" + re.escape(TASK_CLOSE), re.S)
_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)
_JSON_ANY_RE = re.compile(r"(\{.*\})", re.S)


@dataclass
class ChatMessage:
    role: str
    content: str

    def as_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


def msg(role: str, content: str) -> ChatMessage:
    return ChatMessage(role=role, content=content)


def _json_default(obj: Any) -> Any:
    """Tool outputs are numpy scalars and arrays; a prompt only carries JSON."""
    if hasattr(obj, "tolist"):
        return obj.tolist()
    return str(obj)


def render_task(task: dict[str, Any]) -> str:
    """Append the machine-readable task specification to a prompt.

    A real model reads it as structured context; the simulated backend reads it as its
    specification.  Keeping it inside the prompt (instead of in a side channel) is what
    lets both tracks share one code path.
    """
    payload = json.dumps(task, ensure_ascii=False, sort_keys=True, default=_json_default)
    return f"\n{TASK_OPEN}\n{payload}\n{TASK_CLOSE}\n"


def read_task(prompt: str) -> dict[str, Any]:
    m = _TASK_RE.search(prompt)
    if not m:
        raise ValueError("prompt carries no <task_json> specification")
    return json.loads(m.group(1))


def parse_json(text: str) -> dict[str, Any]:
    """Extract the first JSON object from a completion, tolerating prose around it."""
    for pattern in (_JSON_FENCE_RE, _JSON_ANY_RE):
        m = pattern.search(text or "")
        if not m:
            continue
        candidate = m.group(1)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            try:
                return json.loads(_trim_trailing_commas(candidate))
            except json.JSONDecodeError:
                continue
    raise ValueError(f"no JSON object found in completion: {text[:200]!r}")


def _trim_trailing_commas(text: str) -> str:
    return re.sub(r",(\s*[}\]])", r"\1", text)


@dataclass
class LLMResponse:
    text: str
    model: str = ""
    latency_s: float = 0.0
    payload: dict[str, Any] = field(default_factory=dict)
    draws: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)

    def json(self) -> dict[str, Any]:
        return self.payload if self.payload else parse_json(self.text)


class LLMBackend(Protocol):
    name: str
    model: str

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        ...


def as_messages(prompt: "str | Iterable[ChatMessage]", system: str | None = None) -> list[ChatMessage]:
    if isinstance(prompt, str):
        out = ([msg("system", system)] if system else []) + [msg("user", prompt)]
        return out
    items = list(prompt)
    if system:
        items = [msg("system", system), *items]
    return items


def make_llm(
    backend: str | None = None,
    *,
    profile: str | None = None,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    seed: int | None = None,
    temperature: float | None = None,
    timeout_s: int | None = None,
) -> LLMBackend:
    """Instantiate one of the two tracks.

    Precedence: argument, then ``MAKA_LLM_BACKEND`` / ``MAKA_LLM_BASE_URL`` /
    ``MAKA_LLM_MODEL`` / ``MAKA_LLM_API_KEY`` / ``MAKA_LLM_TIMEOUT_S``, then
    ``configs/default.yaml`` -- so track A needs no config edit.
    """
    from ..config import get_config
    from .openai_compat import OpenAICompatLLM
    from .simulated import SimulatedLLM

    cfg = get_config()["llm"]
    env = os.environ
    backend = backend or env.get("MAKA_LLM_BACKEND") or cfg["backend"]
    if backend in ("openai_compat", "lm_studio", "openai"):
        timeout = timeout_s or int(env.get("MAKA_LLM_TIMEOUT_S", "0")) or cfg["timeout_s"]
        return OpenAICompatLLM(
            base_url=base_url or env.get("MAKA_LLM_BASE_URL") or cfg["base_url"],
            model=model or env.get("MAKA_LLM_MODEL") or "gpt-oss-120b",
            api_key=api_key or env.get("MAKA_LLM_API_KEY") or cfg.get("api_key"),
            temperature=cfg["temperature"] if temperature is None else temperature,
            timeout_s=timeout,
        )
    if backend in ("simulated", "offline", "deterministic"):
        return SimulatedLLM(profile=profile, model=model, seed=seed)
    raise ValueError(f"unknown llm backend {backend!r}")
