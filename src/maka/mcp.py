"""MCP endpoint for the bridge: Table 2's 17 tools as Model Context Protocol tools.

Dify 1.21 reaches tools through its "MCP" marketplace plugins (SSE / Streamable HTTP).
This module implements the *streamable HTTP* transport of MCP on top of the stdlib
http.server: JSON-RPC 2.0 over ``POST /mcp`` with SSE-encoded responses
(``Accept: text/event-stream``), session ids through the ``Mcp-Session-Id`` header, and a
``GET /mcp`` server-side SSE stream for keep-alive.

The tool set is the loaded Table-2 registry (same :class:`ToolRegistry` the loop itself
uses), so a Dify agent node calling e.g. ``rb_compute_average`` executes exactly the same
deterministic code as the reproduction.  No third-party dependency is added: the
reproduction keeps its ``pip install -r requirements.txt`` set.
"""

from __future__ import annotations

import json
import threading
import time
import uuid
from typing import Any

SUPPORTED_PROTOCOL_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18")
LATEST_PROTOCOL_VERSION = "2025-06-18"
SERVER_INFO = {"name": "maka-bridge", "version": "1.0.0"}

# JSON-RPC error codes (MCP extends the JSON-RPC 2.0 set)
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


class MCPError(Exception):
    def __init__(self, code: int, message: str, data: Any = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


# --- argument schema (types the sentinel-``None`` defaults cannot express) -------------
_SCALAR_ARG_TYPES: dict[str, dict[str, Any]] = {
    "pair_keys": {"type": "array", "items": {"type": "string"}},
    "parts": {"type": "array", "items": {"type": "string"}},
    "query": {"type": "string"},
    "pair_start": {"type": "string"}, "pair_end": {"type": "string"},
    "part_start": {"type": "string"}, "part_end": {"type": "string"},
    "target_part": {"type": "string"}, "p_pathing_in": {"type": "string"},
    "w_drift_in": {"type": "string"},
    "residual_systematic_signed_in": {"type": "string"},
    "source": {"type": "string"}, "tilt_convention": {"type": "string"},
    "path": {"type": "string"}, "field": {"type": "string"},
    "aggregate": {"type": "string", "enum": ["mean", "median", "min", "max", "sum", "rms"]},
    "normalize": {"type": "boolean"},
    "axis": {"type": "integer", "enum": [0, 1]},
    "ddof": {"type": "integer"},
    "tilt_deg": {"type": "number"},
    "max_radius_offset_in": {"type": "number"},
    "max_length_offset_in": {"type": "number"},
}

_ARG_HINTS: dict[str, str] = {
    "pair_keys": "pair keys like '2+17' (e.g. ['2+17', '15+32'])",
    "parts": "part ids to restrict to",
    "pair_start": "first pair key of a range", "pair_end": "last pair key of a range",
    "part_start": "first part of a range", "part_end": "last part of a range",
    "target_part": "part index to project onto", "p_pathing_in": "pathing deviation input",
    "w_drift_in": "drift magnitude input", "source": "compensation source",
    "tilt_convention": "tilt convention ('paper_text' or 'figure_radial')",
    "path": "path to a serialised knowledge graph", "field": "inspection field to use",
    "aggregate": "aggregation for per-pair values", "normalize": "normalise slices",
    "axis": "0 -> per part, 1 -> per pair", "ddof": "delta degrees of freedom",
    "tilt_deg": "tool tilt angle in degrees",
    "max_radius_offset_in": "shop-floor radius bound (in)",
    "max_length_offset_in": "shop-floor length bound (in)",
    "query": "natural-language retrieval query",
    "residual_systematic_signed_in": "signed systematic residual input",
}

_ARRAY_ARGS = {"pair_keys", "parts"}


def _type_of(default: Any) -> str:
    if isinstance(default, bool):
        return "boolean"
    if isinstance(default, int):
        return "integer"
    if isinstance(default, float):
        return "number"
    return "string"


def _coerce_arguments(args: dict[str, Any]) -> dict[str, Any]:
    """Dify agent nodes sometimes hand arrays over as JSON strings; the tools want lists."""
    out: dict[str, Any] = {}
    for key, value in args.items():
        if key in _ARRAY_ARGS and isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                try:
                    parsed = json.loads(stripped)
                except json.JSONDecodeError:
                    parsed = value
                if isinstance(parsed, list):
                    value = parsed
        out[key] = value
    return out


def tool_schemas(reg: Any) -> list[dict[str, Any]]:
    """Convert the loaded Table-2 registry into MCP ``tools/list`` entries."""
    tools = []
    for name in reg.names:
        spec = reg.get(name)
        properties: dict[str, Any] = {}
        for arg in spec.required_args:
            properties[arg] = dict(_SCALAR_ARG_TYPES.get(arg, {"type": "string"}))
            hint = _ARG_HINTS.get(arg)
            if hint:
                properties[arg]["description"] = hint
        for arg, default in spec.optional_args.items():
            schema = dict(_SCALAR_ARG_TYPES.get(arg, {"type": _type_of(default)}))
            if default is not None:
                schema["default"] = default
            hint = _ARG_HINTS.get(arg)
            if hint:
                schema["description"] = hint
            properties[arg] = schema
        tools.append({
            "name": spec.name,
            "description": f"[{spec.category}] {spec.description}",
            "inputSchema": {"type": "object", "properties": properties,
                            "required": list(spec.required_args)},
        })
    tools.append({
        "name": "execute_plan",
        "description": (
            "[orchestration] 执行 AA 生成的动态工具计划：按顺序调用工具，支持可选的 "
            "{$from: 步骤号, key: 输出键} 绑定。传入包含 calls 和 required_outputs "
            "的 JSON 对象，返回每步输出与缺失的必需输出。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan": {
                    "type": "string",
                    "description": (
                        'JSON 计划，例如 {"calls": [["rb_compute_average", '
                        '{"pair_keys": ["2+17"]}]], "required_outputs": '
                        '["mean_per_pair_in"]}'
                    ),
                }
            },
            "required": ["plan"],
        },
    })
    return tools


# --- sessions --------------------------------------------------------------------------
class MCPSessions:
    def __init__(self) -> None:
        self._sessions: dict[str, float] = {}
        self._lock = threading.Lock()

    def new(self) -> str:
        session = uuid.uuid4().hex
        with self._lock:
            self._sessions[session] = time.time()
        return session

    def __contains__(self, session: str) -> bool:
        with self._lock:
            return session in self._sessions

    def discard(self, session: str) -> None:
        with self._lock:
            self._sessions.pop(session, None)


def sse_event(payload: dict[str, Any]) -> bytes:
    return ("event: message\ndata: " +
            json.dumps(payload, ensure_ascii=False) + "\n\n").encode("utf-8")


def jsonrpc_error(id_: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return {"jsonrpc": "2.0", "id": id_, "error": error}


def _call_tool(service: Any, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "execute_plan":
            result = service.execute_plan(arguments.get("plan"))
            text = json.dumps(result, ensure_ascii=False, indent=2)
            return {
                "content": [{"type": "text", "text": text}],
                "isError": not bool(result.get("ok")),
            }
        result = service.execute_tool({"tool": name, "args": _coerce_arguments(arguments)})
    except KeyError:
        raise MCPError(INVALID_PARAMS, f"tool '{name}' is not in the loaded library T")
    except Exception as exc:
        if "not in the loaded library" in str(exc):
            raise MCPError(INVALID_PARAMS, f"tool '{name}' is not in the loaded library T")
        raise MCPError(INTERNAL_ERROR, f"{type(exc).__name__}: {exc}")
    text = json.dumps(result, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": text}], "isError": not bool(result["ok"])}


def dispatch(service: Any, request: dict[str, Any],
             sessions: MCPSessions) -> tuple[dict[str, Any] | None, str | None]:
    """Handle one JSON-RPC request.

    Returns ``(response, new_session)``; ``response=None`` means a notification (HTTP 202,
    no body), ``new_session`` is the session id to return on the ``initialize`` response.
    """
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        raise MCPError(INVALID_REQUEST, "request is not a JSON-RPC 2.0 object")
    method = request.get("method")
    id_ = request.get("id")
    params = request.get("params") or {}
    if not isinstance(method, str):
        raise MCPError(INVALID_REQUEST, "missing method")

    if method == "initialize":
        if not isinstance(params, dict):
            raise MCPError(INVALID_PARAMS, "initialize params must be an object")
        requested = params.get("protocolVersion", LATEST_PROTOCOL_VERSION)
        version = requested if requested in SUPPORTED_PROTOCOL_VERSIONS \
            else LATEST_PROTOCOL_VERSION
        result = {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }
        return {"jsonrpc": "2.0", "id": id_, "result": result}, sessions.new()

    if method == "ping":
        return {"jsonrpc": "2.0", "id": id_, "result": {}}, None

    if method == "tools/list":
        from .tools.registry import default_registry

        return {"jsonrpc": "2.0", "id": id_,
                "result": {"tools": tool_schemas(default_registry(with_kg=True))}}, None

    if method == "tools/call":
        if not isinstance(params, dict) or not isinstance(params.get("name"), str):
            raise MCPError(INVALID_PARAMS, "tools/call requires params.name")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            raise MCPError(INVALID_PARAMS, "tools/call arguments must be an object")
        result = _call_tool(service, params["name"], arguments)
        return {"jsonrpc": "2.0", "id": id_, "result": result}, None

    if method in ("notifications/initialized", "notifications/cancelled"):
        return None, None

    raise MCPError(METHOD_NOT_FOUND, f"method not found: {method}")
