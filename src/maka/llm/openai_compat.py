"""Track A: a real OpenAI-compatible chat server (LM Studio, Section 4.3/4.4).

The paper runs gpt-oss-120b locally through LM Studio and exposes it over the
OpenAI-compatible API.  This client needs no SDK -- one POST to ``/chat/completions``.
"""

from __future__ import annotations

import time
from typing import Any, Sequence

import requests

from .base import ChatMessage, LLMResponse, parse_json


class OpenAICompatLLM:
    name = "openai_compat"

    RETRYABLE_STATUS = (429, 500, 502, 503, 504)

    def __init__(
        self,
        base_url: str = "http://localhost:1234/v1",
        model: str = "gpt-oss-120b",
        temperature: float = 0.0,
        timeout_s: int = 120,
        max_tokens: int | None = None,
        api_key: str | None = None,
        max_retries: int = 2,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.timeout_s = timeout_s
        self.max_tokens = max_tokens
        self.api_key = api_key
        self.max_retries = max_retries

    def complete(self, messages: Sequence[ChatMessage]) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [m.as_dict() for m in messages],
            "temperature": self.temperature,
        }
        if self.max_tokens is not None:
            payload["max_tokens"] = self.max_tokens
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        t0 = time.perf_counter()
        resp = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = requests.post(f"{self.base_url}/chat/completions", json=payload,
                                     headers=headers, timeout=self.timeout_s)
                if resp.status_code in self.RETRYABLE_STATUS and attempt < self.max_retries:
                    time.sleep(2 * (attempt + 1))
                    continue
                resp.raise_for_status()
                break
            except requests.RequestException:
                if attempt >= self.max_retries:
                    raise
                time.sleep(2 * (attempt + 1))
        assert resp is not None
        body = resp.json()
        text = body["choices"][0]["message"]["content"]
        latency = time.perf_counter() - t0

        payload_out: dict[str, Any] = {}
        try:
            payload_out = parse_json(text)
        except ValueError:
            pass  # free-form answers are legitimate for the KGA/AA narrative steps

        return LLMResponse(
            text=text,
            model=body.get("model", self.model),
            latency_s=latency,
            payload=payload_out,
            raw={"usage": body.get("usage", {})},
        )

    def health(self) -> dict[str, Any]:
        """Probe the server the way LM Studio exposes it (``GET /models``)."""
        resp = requests.get(f"{self.base_url}/models", timeout=10)
        resp.raise_for_status()
        return resp.json()
