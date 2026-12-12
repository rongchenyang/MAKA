"""Dify <-> MAKA bridge: the paper's four-agent loop behind an HTTP surface.

The integration puts Dify in front (chat page, app management, multi-user) and this
process in back: Dify's *OpenAI-API-compatible* model provider talks to
``POST /v1/chat/completions``, a Dify workflow can call ``POST /ask`` for the structured
result, a Dify agent can import the Table-2 tool library through ``POST /tools/execute``
(OpenAPI spec at ``GET /openapi.json``), and a Dify *external knowledge base* can read the
machining graph through ``POST /retrieval``.

Endpoints
    GET  /health                 liveness + what this process was built with
    GET  /v1/models              MAKA presets, OpenAI-style list
    POST /v1/chat/completions    OpenAI-compatible chat (``stream`` supported)
    POST /ask                    one query, full ``LoopResult`` + audit trail as JSON
    POST /tools/execute          run one Table-2 tool: ``{"tool": ..., "args": {...}}``
    GET  /tools                  the tool catalogue of the loaded registry
    POST /retrieval              Dify External Knowledge API against ``c_t = R_K(q, G_t)``
    GET  /openapi.json           OpenAPI 3.0.3 document for Dify custom-tool import
    GET  /docs                   one-page human-readable cheat sheet

Only the standard library is used for transport, so the reproduction keeps its
``numpy/pandas/scipy/matplotlib/PyYAML/requests`` dependency set.  The loop itself is the
same :class:`maka.runtime.Runtime` every benchmark and script uses; nothing here changes a
reproduced number.

Run it with ``python scripts/serve_maka.py``.
"""

from __future__ import annotations

import json
import math
import sys
import threading
import time
import traceback
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

import numpy as np
import pandas as pd

from .constants import ALL_TOOLS
from .runtime import Runtime, build_orchestrator
from .state import State
from .tools.registry import default_registry

MAX_BODY_BYTES = 8 * 1024 * 1024
DEFAULT_PUBLIC_BASE_URL = "http://host.docker.internal:8000"


# --- errors -------------------------------------------------------------------------
class BridgeError(Exception):
    status = HTTPStatus.BAD_REQUEST

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        if status is not None:
            self.status = status


class NotFound(BridgeError):
    status = HTTPStatus.NOT_FOUND


class UpstreamError(BridgeError):
    status = HTTPStatus.BAD_GATEWAY


# --- JSON helpers -------------------------------------------------------------------
def jsonable(value: Any, *, _depth: int = 0, max_items: int = 400) -> Any:
    """Make tool outputs / loop results safe for ``json.dumps``.

    numpy scalars become Python numbers, arrays become lists (capped so a 30-point
    inspection array never blows up a chat answer), DataFrames become a preview, and
    NaN/inf become ``null`` -- Dify's JSON parser rejects bare ``NaN``.
    """
    if _depth > 6:
        return "…"
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return None if (math.isnan(value) or math.isinf(value)) else value
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        f = float(value)
        return None if (math.isnan(f) or math.isinf(f)) else f
    if isinstance(value, np.ndarray):
        items = value.tolist()
        return jsonable(items, _depth=_depth + 1, max_items=max_items)
    if isinstance(value, pd.DataFrame):
        return dataframe_preview(value)
    if isinstance(value, dict):
        return {str(k): jsonable(v, _depth=_depth + 1, max_items=max_items)
                for k, v in list(value.items())[:max_items]}
    if isinstance(value, (list, tuple, set)):
        out = [jsonable(v, _depth=_depth + 1, max_items=max_items) for v in list(value)[:max_items]]
        if len(value) > max_items:
            out.append(f"… ({len(value) - max_items} more)")
        return out
    return str(value)


def dataframe_preview(df: pd.DataFrame, limit: int = 50) -> dict[str, Any]:
    head = df.head(limit)
    return {
        "columns": [str(c) for c in head.columns],
        "rows": [[jsonable(v) for v in row] for row in head.itertuples(index=False, name=None)],
        "n_rows": int(len(df)),
        "truncated": len(df) > limit,
    }


def approx_tokens(text: str) -> int:
    """Rough token estimate: CJK counts ~1 token per character, ASCII ~4 chars per token."""
    if not text:
        return 0
    cjk = sum(1 for ch in text if "\u3400" <= ch <= "\u9fff" or "\uf900" <= ch <= "\ufaff")
    other = len(text) - cjk
    return max(1, cjk + other // 4)


def query_from_messages(messages: Any) -> str:
    """Take the newest user turn out of an OpenAI ``messages`` array."""
    if isinstance(messages, str):
        text = messages.strip()
        if text:
            return text
        raise BridgeError("`messages` is empty")
    if not isinstance(messages, list):
        raise BridgeError("`messages` must be a list of {role, content} objects")
    for item in reversed(messages):
        if not isinstance(item, dict) or item.get("role") != "user":
            continue
        text = _content_text(item.get("content"))
        if text.strip():
            return text.strip()
    raise BridgeError("no non-empty user message found in `messages`")


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):  # OpenAI multimodal parts
        parts = []
        for part in content:
            if isinstance(part, dict):
                if isinstance(part.get("text"), str):
                    parts.append(part["text"])
                elif part.get("type") == "text" and isinstance(part.get("content"), str):
                    parts.append(part["content"])
        return "\n".join(parts)
    return ""


# --- model presets ------------------------------------------------------------------
@dataclass(frozen=True)
class ModelPreset:
    """One addressable configuration of the loop, exposed as a Dify model id."""

    id: str
    summary: str
    enable_critic: bool = True
    with_kg: bool = True
    mode: str = "maka"
    max_turns: int | None = None


PRESETS: dict[str, ModelPreset] = {
    "maka": ModelPreset(
        "maka", "完整 MAKA 回路：CA 路由 → AA/KGA → CRA 评审（含知识图谱）"),
    "maka-nocritic": ModelPreset(
        "maka-nocritic", "消融臂：关闭评审代理 CRA（论文 §4.4.2 的 without-critic 对照）",
        enable_critic=False),
    "maka-nokg": ModelPreset(
        "maka-nokg", "消融臂：不挂知识图谱（论文 §4.4.3 的 no-KG 对照）", with_kg=False),
    "maka-single": ModelPreset(
        "maka-single", "基线臂：单次生成 single-shot（论文 §4.4.1 的单次调用对照）",
        enable_critic=False, mode="single_shot", max_turns=1),
}


class MakaService:
    """Holds the runtimes; one per (preset, profile, kg) tuple, built lazily."""

    def __init__(
        self,
        *,
        profile: str | None = None,
        backend: str | None = None,
        model: str | None = None,
        seed: int | None = 1,
        with_kg: bool = True,
        max_turns: int | None = None,
        api_key: str | None = None,
        include_trace: bool = True,
    ) -> None:
        self.profile = profile
        self.backend = backend
        self.model = model
        self.seed = seed
        self.with_kg = with_kg
        self.max_turns = max_turns
        self.api_key = api_key
        self.include_trace = include_trace
        self._runtimes: dict[tuple[str, str, bool], tuple[Runtime, threading.Lock]] = {}
        self._mu = threading.Lock()

    # --- wiring ------------------------------------------------------------------
    def resolve(self, model_name: str | None) -> tuple[ModelPreset, str | None]:
        raw = (model_name or "").strip()
        base, sep, profile = raw.partition("@")
        if sep:
            preset = PRESETS.get(base) or PRESETS["maka"]
            profile = profile or self.profile
        elif raw in PRESETS:
            preset, profile = PRESETS[raw], self.profile
        elif raw:
            # a bare profile name ("GPT-OSS-20b") is a friendly alias for maka@<profile>
            preset, profile = PRESETS["maka"], raw
        else:
            preset, profile = PRESETS["maka"], self.profile
        return preset, profile

    def runtime(self, preset: ModelPreset, profile: str | None, *,
                force_kg: bool | None = None) -> tuple[Runtime, threading.Lock]:
        use_kg = (preset.with_kg and self.with_kg) if force_kg is None else bool(force_kg)
        key = (preset.id, profile or "", use_kg)
        with self._mu:
            entry = self._runtimes.get(key)
            if entry is None:
                turns = preset.max_turns if preset.max_turns is not None else self.max_turns
                rt = build_orchestrator(
                    profile=profile,
                    backend=self.backend,
                    model=self.model,
                    seed=self.seed,
                    enable_critic=preset.enable_critic,
                    mode=preset.mode,
                    with_kg=use_kg,
                    max_turns=turns,
                )
                entry = (rt, threading.Lock())
                self._runtimes[key] = entry
            return entry

    def run_query(self, query: str, preset: ModelPreset, profile: str | None):
        rt, lock = self.runtime(preset, profile)
        with lock:
            return rt.ask(query)

    # --- rendering ---------------------------------------------------------------
    def render(self, result, *, include_trace: bool | None = None) -> str:
        text = (result.answer or "").strip() or "（MAKA 回路没有产生答案）"
        want = self.include_trace if include_trace is None else include_trace
        if not want:
            return text
        headline = (f"**MAKA 审计链**：decision=`{result.decision}` · turns={result.turns} · "
                    f"{result.runtime_s:.2f} s · F1={result.f1:.2f}")
        if result.escalated:
            headline += " · **预算耗尽，已转人工复核**"
        lines = ["", "---", headline]
        if result.route is not None:
            cats = "、".join(result.route.tool_categories) or "—"
            lines.append(f"- 路由：`{result.route.agent_id}` → {cats}")
        steps = result.analysis.steps if result.analysis else []
        if steps:
            chain = " → ".join(f"`{s.tool}`{'✓' if s.ok else '✗'}" for s in steps[:8])
            if len(steps) > 8:
                chain += " → …"
            lines.append(f"- 工具：{chain}")
        if result.evidence is not None:
            lines.append(f"- 证据：{len(result.evidence.evidence_ids)} 条 KG 三元组")
        lines.append(f"- 评审：{' → '.join(result.decisions) or '—'}")
        return text + "\n" + "\n".join(lines)

    def completion(self, body: dict[str, Any]) -> dict[str, Any]:
        query = query_from_messages(body.get("messages"))
        preset, profile = self.resolve(body.get("model"))
        result = self.run_query(query, preset, profile)
        content = self.render(result)
        prompt_text = "".join(_content_text(m.get("content")) for m in body["messages"]
                              if isinstance(m, dict))
        usage = {
            "prompt_tokens": approx_tokens(prompt_text),
            "completion_tokens": approx_tokens(content),
        }
        usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]
        payload = {
            "id": f"chatcmpl-maka-{int(time.time() * 1000)}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": preset.id + (f"@{profile}" if profile else ""),
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }],
            "usage": usage,
            "system_fingerprint": "maka",
            "maka": jsonable(result.as_dict()),
        }
        return payload

    # --- structured endpoints ------------------------------------------------------
    def ask(self, body: dict[str, Any]) -> dict[str, Any]:
        query = body.get("query")
        if not isinstance(query, str) or not query.strip():
            raise BridgeError("`query` is required")
        preset, profile = self.resolve(body.get("model"))
        result = self.run_query(query.strip(), preset, profile)
        payload = jsonable(result.as_dict())
        payload["preset"] = preset.id
        payload["profile"] = profile
        payload["answer_markdown"] = self.render(
            result, include_trace=bool(body.get("include_trace", True)))
        payload["trace"] = jsonable(result.trace())
        return payload

    def tool_catalogue(self, model_name: str | None = None) -> list[dict[str, Any]]:
        preset, _ = self.resolve(model_name)
        use_kg = preset.with_kg and self.with_kg
        reg = default_registry(with_kg=use_kg)
        return [
            {
                "name": spec.name,
                "category": spec.category,
                "description": spec.description,
                "required_args": list(spec.required_args),
                "optional_args": list(spec.optional_args),
            }
            for spec in (reg.get(n) for n in reg.names)
        ]

    def execute_tool(self, body: dict[str, Any]) -> dict[str, Any]:
        name = body.get("tool") or body.get("name")
        args = body.get("args") or body.get("arguments") or {}
        if not isinstance(name, str) or not name:
            raise BridgeError("`tool` is required")
        if not isinstance(args, dict):
            raise BridgeError("`args` must be an object")
        preset, profile = self.resolve(body.get("model"))
        rt, lock = self.runtime(preset, profile)
        registry = rt.orchestrator.registry
        if name not in registry:
            raise NotFound(f"tool '{name}' is not in the loaded library T")
        state = State()
        with lock:
            result = registry.execute(name, args, rt.orchestrator.ctx, state)
        return {
            "tool": name,
            "ok": bool(result.ok),
            "output_ref": result.output_ref,
            "error": result.error,
            "values": jsonable(result.values),
            "table": None if result.table is None else dataframe_preview(result.table),
        }

    def retrieve(self, body: dict[str, Any]) -> dict[str, Any]:
        query = body.get("query")
        if not isinstance(query, str) or not query.strip():
            raise BridgeError("`query` is required")
        setting = body.get("retrieval_setting") or {}
        try:
            top_k = int(setting.get("top_k") or 4)
            threshold = float(setting.get("score_threshold") or 0.0)
        except (TypeError, ValueError) as exc:
            raise BridgeError(f"invalid retrieval_setting: {exc}") from exc

        preset = ModelPreset("maka", "knowledge retrieval", enable_critic=False)
        rt, lock = self.runtime(preset, self.profile, force_kg=True)
        with lock:
            result = rt.orchestrator.registry.execute(
                "kg_retrieve", {"query": query.strip()}, rt.orchestrator.ctx, State())
        if not result.ok:
            raise UpstreamError(result.error or "kg_retrieve failed")

        rows = result.table.to_dict("records") if result.table is not None else []
        records = []
        for row in rows:
            score = float(row.get("score") or 0.0)
            if score < threshold:
                continue
            content = (f"{row.get('ENTITY_1')} —[{row.get('RELATIONSHIP_TYPE')}]→ "
                       f"{row.get('ENTITY_2')}。{row.get('RELATIONSHIP_DESCRIPTION')}")
            records.append({
                "content": content,
                "score": round(score, 6),
                "title": str(row.get("triple_id")),
                "metadata": {
                    "document": row.get("document"),
                    "figure_reference": row.get("FIGURE_REFERENCE"),
                    "hop": row.get("hop"),
                },
            })
        return {"records": records[:top_k], "query": query.strip()}


# --- OpenAPI document ---------------------------------------------------------------
def openapi_spec(public_base_url: str = DEFAULT_PUBLIC_BASE_URL) -> dict[str, Any]:
    """The document Dify imports as a custom tool (Tools -> Custom -> Import)."""
    tool_enum = sorted(ALL_TOOLS)
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "MAKA decision-support bridge",
            "description": (
                "MAKA (arXiv:2605.04003v1) reproduction: the four-agent loop as a backend "
                "for Dify. /ask runs one query through CA -> AA/KGA -> CRA and returns the "
                "full audit trail; /tools/execute runs one Table-2 tool; /retrieval serves "
                "the machining knowledge graph as a Dify external knowledge base."
            ),
            "version": "1.0.0",
        },
        "servers": [{"url": public_base_url}],
        "paths": {
            "/ask": {
                "post": {
                    "operationId": "maka_ask",
                    "summary": "Run one MAKA query and return answer + audit trail",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["query"],
                            "properties": {
                                "query": {"type": "string",
                                          "description": "Natural-language question about the rotor-blade case"},
                                "model": {"type": "string",
                                          "description": "Preset id, optionally suffixed with @profile"},
                                "include_trace": {"type": "boolean", "default": True},
                            },
                        }}},
                    },
                    "responses": {"200": {"description": "LoopResult with answer, decision, trace",
                                          "content": {"application/json": {"schema": {"type": "object"}}}}},
                }
            },
            "/tools/execute": {
                "post": {
                    "operationId": "maka_tool",
                    "summary": "Execute one tool from Table 2 of the paper",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["tool"],
                            "properties": {
                                "tool": {"type": "string", "enum": tool_enum},
                                "args": {"type": "object", "additionalProperties": True},
                                "model": {"type": "string"},
                            },
                        }}},
                    },
                    "responses": {"200": {"description": "ToolResult: ok, values, table preview",
                                          "content": {"application/json": {"schema": {"type": "object"}}}}},
                }
            },
            "/retrieval": {
                "post": {
                    "operationId": "maka_retrieval",
                    "summary": "External knowledge retrieval (Dify External Knowledge API)",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["query"],
                            "properties": {
                                "knowledge_id": {"type": "string", "default": "maka-kg"},
                                "query": {"type": "string"},
                                "retrieval_setting": {
                                    "type": "object",
                                    "properties": {
                                        "top_k": {"type": "integer", "default": 4},
                                        "score_threshold": {"type": "number", "default": 0.0},
                                    },
                                },
                            },
                        }}},
                    },
                    "responses": {"200": {"description": "records: content/score/title/metadata",
                                          "content": {"application/json": {"schema": {"type": "object"}}}}},
                }
            },
            "/health": {
                "get": {
                    "operationId": "maka_health",
                    "summary": "Liveness and build information",
                    "responses": {"200": {"description": "status ok",
                                          "content": {"application/json": {"schema": {"type": "object"}}}}},
                }
            },
            "/v1/chat/completions": {
                "post": {
                    "operationId": "maka_chat",
                    "summary": "OpenAI-compatible chat completion backed by the MAKA loop",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["messages"],
                            "properties": {
                                "model": {"type": "string"},
                                "messages": {"type": "array", "items": {"type": "object"}},
                                "stream": {"type": "boolean", "default": False},
                            },
                        }}},
                    },
                    "responses": {"200": {"description": "chat.completion or SSE stream",
                                          "content": {"application/json": {"schema": {"type": "object"}}}}},
                }
            },
        },
        "components": {
            "securitySchemes": {
                "bearerAuth": {"type": "http", "scheme": "bearer"},
            }
        },
    }


# --- HTTP plumbing ------------------------------------------------------------------
class MakaRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "MakaBridge/1.0"
    service: MakaService  # bound in make_server
    public_base_url: str = DEFAULT_PUBLIC_BASE_URL

    # --- helpers -----------------------------------------------------------------
    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write(f"[maka] {time.strftime('%H:%M:%S')} {self.address_string()} "
                         f"{fmt % args}\n")

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers",
                         "Authorization, Content-Type, X-Requested-With")

    def _authorized(self, path: str) -> bool:
        key = self.service.api_key
        if not key or path in ("/health", "/openapi.json"):
            return True
        header = self.headers.get("Authorization", "")
        return header in (f"Bearer {key}", key)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            raise BridgeError("request body is empty")
        if length > MAX_BODY_BYTES:
            raise BridgeError("request body too large", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BridgeError(f"invalid JSON body: {exc}") from exc
        if not isinstance(body, dict):
            raise BridgeError("JSON body must be an object")
        return body

    def _send_json(self, status: int, payload: Any) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def _error(self, status: int, message: str, kind: str = "bridge_error") -> None:
        self._send_json(status, {"error": {"type": kind, "message": message, "code": int(status)}})

    def _write_chunk(self, data: bytes) -> None:
        self.wfile.write(f"{len(data):X}\r\n".encode("ascii"))
        self.wfile.write(data)
        self.wfile.write(b"\r\n")

    # --- verbs -------------------------------------------------------------------
    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        try:
            if not self._authorized(path):
                raise BridgeError("missing or invalid bearer token", HTTPStatus.UNAUTHORIZED)
            if path == "/health":
                self._send_json(HTTPStatus.OK, {
                    "status": "ok",
                    "service": "maka-dify-bridge",
                    "backend": self.service.backend or "config",
                    "profile": self.service.profile,
                    "with_kg": self.service.with_kg,
                    "presets": list(PRESETS),
                })
            elif path == "/v1/models":
                self._send_json(HTTPStatus.OK, {
                    "object": "list",
                    "data": [{"id": pid, "object": "model", "created": 0,
                              "owned_by": "maka", "description": preset.summary}
                             for pid, preset in PRESETS.items()],
                })
            elif path == "/openapi.json":
                self._send_json(HTTPStatus.OK, openapi_spec(self.public_base_url))
            elif path == "/tools":
                self._send_json(HTTPStatus.OK,
                                {"tools": self.service.tool_catalogue(), "n_tools":
                                 len(self.service.tool_catalogue())})
            elif path == "/docs":
                self._send_html(HTTPStatus.OK, _DOCS_HTML)
            else:
                raise NotFound(f"no route for GET {path}")
        except BridgeError as exc:
            self._error(exc.status, str(exc))
        except Exception as exc:  # pragma: no cover - defensive
            traceback.print_exc()
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, f"{type(exc).__name__}: {exc}")

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        try:
            if not self._authorized(path):
                raise BridgeError("missing or invalid bearer token", HTTPStatus.UNAUTHORIZED)
            body = self._read_json()
            if path == "/v1/chat/completions":
                if body.get("stream"):
                    self._stream_chat(body)
                else:
                    self._send_json(HTTPStatus.OK, self.service.completion(body))
            elif path == "/ask":
                self._send_json(HTTPStatus.OK, self.service.ask(body))
            elif path == "/tools/execute":
                self._send_json(HTTPStatus.OK, self.service.execute_tool(body))
            elif path == "/retrieval":
                self._send_json(HTTPStatus.OK, self.service.retrieve(body))
            else:
                raise NotFound(f"no route for POST {path}")
        except BridgeError as exc:
            self._error(exc.status, str(exc))
        except Exception as exc:  # pragma: no cover - defensive
            traceback.print_exc()
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, f"{type(exc).__name__}: {exc}")

    # --- streaming ---------------------------------------------------------------
    def _stream_chat(self, body: dict[str, Any]) -> None:
        # MAKA's loop is synchronous; streaming here means *transport* streaming of the
        # finished answer, which is what an OpenAI-compatible front-end needs.  It is not
        # token-by-token generation of a live model.
        payload = self.service.completion(body)
        content = payload["choices"][0]["message"]["content"]
        model_id = payload["model"]
        chunk_id = payload["id"]
        created = payload["created"]

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Transfer-Encoding", "chunked")
        self._cors()
        self.end_headers()
        self.close_connection = True  # keep the framing simple and terminate on EOF

        def event(delta: dict[str, Any], finish: str | None = None) -> bytes:
            data = {
                "id": chunk_id, "object": "chat.completion.chunk",
                "created": created, "model": model_id,
                "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
            }
            return f"data: {json.dumps(data, ensure_ascii=False)}\n\n".encode("utf-8")

        try:
            self._write_chunk(event({"role": "assistant"}))
            step = 40
            for i in range(0, len(content), step):
                self._write_chunk(event({"content": content[i:i + step]}))
            self._write_chunk(event({}, finish="stop"))
            self._write_chunk(b"data: [DONE]\n\n")
            self._write_chunk(b"")
        except (BrokenPipeError, ConnectionResetError):  # pragma: no cover - client hung up
            pass

    def _send_html(self, status: int, html: str) -> None:
        data = html.encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)


class MakaHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_server(host: str, port: int, service: MakaService, *,
                public_base_url: str = DEFAULT_PUBLIC_BASE_URL) -> MakaHTTPServer:
    handler = type("BoundMakaHandler", (MakaRequestHandler,),
                   {"service": service, "public_base_url": public_base_url})
    return MakaHTTPServer((host, port), handler)


def serve(host: str = "0.0.0.0", port: int = 8000, service: MakaService | None = None,
          **kwargs: Any) -> None:
    service = service or MakaService(**kwargs)
    httpd = make_server(host, port, service)
    print(f"MAKA bridge listening on http://{host}:{port}  (Ctrl+C to stop)", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye", flush=True)
    finally:
        httpd.server_close()


_DOCS_HTML = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>MAKA bridge</title>
<style>body{font:15px/1.6 -apple-system,"Microsoft YaHei",sans-serif;max-width:860px;
margin:40px auto;padding:0 20px;color:#1f2328}code{background:#f3f4f6;padding:2px 5px;
border-radius:4px}pre{background:#0f172a;color:#e2e8f0;padding:14px 16px;border-radius:8px;
overflow:auto}td,th{padding:6px 10px;border-bottom:1px solid #e5e7eb;text-align:left}</style>
<h1>MAKA × Dify bridge</h1>
<p>把本进程当作 Dify 的「OpenAI-API 兼容」模型供应商即可。模型 ID：
<code>maka</code>（完整回路）、<code>maka-nocritic</code>、<code>maka-nokg</code>、
<code>maka-single</code>，后缀 <code>@GPT-OSS-20b</code> 可切模型剖面。</p>
<table><tr><th>端点</th><th>用途</th></tr>
<tr><td><code>POST /v1/chat/completions</code></td><td>Dify 模型供应商（流式/非流式）</td></tr>
<tr><td><code>POST /ask</code></td><td>工作流 HTTP 节点：完整审计链 JSON</td></tr>
<tr><td><code>POST /tools/execute</code></td><td>Dify 自定义工具：论文表 2 的 17 个工具</td></tr>
<tr><td><code>POST /retrieval</code></td><td>Dify 外部知识库：§3.3 检索 c_t</td></tr>
<tr><td><code>GET /openapi.json</code></td><td>导入 Dify 自定义工具的 OpenAPI 文档</td></tr>
</table>
<pre>curl http://127.0.0.1:8000/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -d '{"model":"maka","messages":[{"role":"user",
       "content":"pair 2+17 的平均每面偏差是多少？"}]}'</pre>
</html>"""
