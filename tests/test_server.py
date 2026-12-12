"""HTTP-level tests for the Dify bridge in :mod:`maka.server`.

These speak to a real ``ThreadingHTTPServer`` on an ephemeral port with ``urllib`` -- the
same wire format Dify's OpenAI-compatible provider and custom-tool importer use -- so a
regression in status codes, JSON shapes or SSE framing fails here rather than in Dify.
"""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from maka.server import MakaService, make_server


@pytest.fixture(scope="module")
def base_url():
    service = MakaService(profile="GPT-OSS-20b", seed=1, with_kg=False)
    httpd = make_server("127.0.0.1", 0, service)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()
        httpd.server_close()


def _request(url: str, payload: dict | None = None, method: str = "GET", timeout: int = 180):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8"), dict(exc.headers)


def _post(base: str, path: str, payload: dict, timeout: int = 180):
    return _request(base + path, payload, "POST", timeout)


def test_health_and_models(base_url):
    status, body, _ = _request(base_url + "/health")
    assert status == 200
    health = json.loads(body)
    assert health["status"] == "ok"
    assert "maka" in health["presets"]

    status, body, _ = _request(base_url + "/v1/models")
    ids = {m["id"] for m in json.loads(body)["data"]}
    assert {"maka", "maka-nocritic", "maka-nokg", "maka-single"} <= ids


def test_openapi_document(base_url):
    status, body, _ = _request(base_url + "/openapi.json")
    assert status == 200
    spec = json.loads(body)
    assert spec["openapi"].startswith("3.")
    assert {"/ask", "/tools/execute", "/retrieval"} <= set(spec["paths"])
    enum = spec["paths"]["/tools/execute"]["post"]["requestBody"]["content"][
        "application/json"]["schema"]["properties"]["tool"]["enum"]
    assert "rb_compute_values" in enum and len(enum) == 17


def test_chat_completion_non_stream(base_url):
    status, body, headers = _post(base_url, "/v1/chat/completions", {
        "model": "maka",
        "messages": [{"role": "user", "content": "pair 2+17 的平均每面偏差是多少？"}],
    })
    assert status == 200
    assert headers.get("Content-Type", "").startswith("application/json")
    data = json.loads(body)
    assert data["object"] == "chat.completion"
    assert data["model"] == "maka@GPT-OSS-20b"
    content = data["choices"][0]["message"]["content"]
    assert "MAKA 审计链" in content            # trace appendix on by default
    assert data["usage"]["total_tokens"] > 0
    assert data["maka"]["decision"] in ("accept", "revise", "escalate")
    assert data["maka"]["route"]["agent_id"]


def test_chat_completion_stream_matches_non_stream(base_url):
    payload = {"model": "maka", "stream": True,
               "messages": [{"role": "user", "content": "pair 4+19 的标准差是多少？"}]}
    status, raw, headers = _post(base_url, "/v1/chat/completions", payload)
    assert status == 200
    assert headers.get("Content-Type", "").startswith("text/event-stream")
    events = [line[6:] for line in raw.splitlines() if line.startswith("data: ")]
    assert events[-1].strip() == "[DONE]"
    pieces = []
    for event in events[:-1]:
        chunk = json.loads(event)
        assert chunk["object"] == "chat.completion.chunk"
        pieces.append(chunk["choices"][0]["delta"].get("content") or "")
    streamed = "".join(pieces)

    status, body, _ = _post(base_url, "/v1/chat/completions", {
        "model": "maka",
        "messages": [{"role": "user", "content": "pair 4+19 的标准差是多少？"}],
    })
    direct = json.loads(body)["choices"][0]["message"]["content"]
    # the appendix prints runtime_s, so compare the answer body only
    assert streamed.split("\n")[0] == direct.split("\n")[0]
    assert streamed.startswith("Answer to:") or streamed.startswith("（")


def test_ask_returns_audit_trail(base_url):
    status, body, _ = _post(base_url, "/ask", {
        "query": "pair 3+18 的磨损漂移斜率是多少？", "model": "maka-nocritic"})
    assert status == 200
    data = json.loads(body)
    assert data["query"].startswith("pair 3+18")
    assert data["preset"] == "maka-nocritic"
    assert data["critic_enabled"] is False
    assert data["answer"]
    assert data["trace"], "audit trail must not be empty"
    assert {"turn", "actor", "event"} <= set(data["trace"][0])


def test_tool_endpoint_shapes(base_url):
    status, body, _ = _post(base_url, "/tools/execute", {
        "tool": "rb_compute_values", "args": {"pair_keys": ["2+17"]}})
    assert status == 200
    data = json.loads(body)
    assert data["ok"] is True
    assert data["values"]["labels"] == ["2+17"]
    assert data["table"]["n_rows"] == 1

    # axis=0 aggregates across pairs -> one row per part (16)
    status, body, _ = _post(base_url, "/tools/execute", {
        "tool": "rb_compute_values", "args": {"axis": 0}})
    data = json.loads(body)
    assert data["ok"] is True and len(data["values"]["values"]) == 16

    status, body, _ = _post(base_url, "/tools/execute",
                            {"tool": "missing_tool", "args": {}})
    assert status == 404
    assert json.loads(body)["error"]["code"] == 404

    status, body, _ = _post(base_url, "/tools/execute",
                            {"tool": "rb_compute_values", "args": {"bogus": 1}})
    assert status == 200
    data = json.loads(body)
    assert data["ok"] is False and "bogus" in data["error"]


def test_retrieval_matches_dify_external_knowledge(base_url):
    status, body, _ = _post(base_url, "/retrieval", {
        "knowledge_id": "maka-kg",
        "query": "tool wear compensation",
        "retrieval_setting": {"top_k": 3, "score_threshold": 0.0},
    })
    assert status == 200
    records = json.loads(body)["records"]
    assert 1 <= len(records) <= 3
    first = records[0]
    assert {"content", "score", "title", "metadata"} <= set(first)
    assert first["metadata"]["document"]

    status, body, _ = _post(base_url, "/retrieval", {
        "query": "tool wear", "retrieval_setting": {"top_k": 2, "score_threshold": 99.0}})
    assert json.loads(body)["records"] == []


def test_auth_and_cors():
    service = MakaService(profile="GPT-OSS-20b", seed=1, with_kg=False, api_key="secret")
    httpd = make_server("127.0.0.1", 0, service)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        assert _request(base + "/health")[0] == 200          # health stays open
        assert _request(base + "/v1/models")[0] == 401      # everything else guarded

        req = urllib.request.Request(base + "/v1/models",
                                     headers={"Authorization": "Bearer secret"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            assert resp.status == 200
            assert resp.headers["Access-Control-Allow-Origin"] == "*"

        req = urllib.request.Request(base + "/v1/models", method="OPTIONS")
        with urllib.request.urlopen(req, timeout=30) as resp:
            assert resp.status == 204
            assert "POST" in resp.headers["Access-Control-Allow-Methods"]
    finally:
        httpd.shutdown()
        httpd.server_close()
