"""Import updated canvas graph into Dify's workflow draft via console API.

Usage: python scripts/_import_canvas.py
Requires: docker desktop running, Dify up, bridge JSON already built.
"""
from __future__ import annotations
import json
import subprocess
import sys
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH_PATH = ROOT / "dify" / "maka-canvas" / "maka_chatflow_graph.json"
APP_ID = "820e4418-fe4f-4960-9230-80e506659a99"
DRAFT_WORKFLOW_ID = "c517f39d-ce86-48e7-91dd-a399757929af"
TENANT_ID = "20e2d3b7-bd60-4672-a33d-59e5ff92a5a9"
DIFY_BASE = "http://localhost"


def _psql(sql: str) -> str:
    """Run a psql query inside the postgres container and return stdout (stripped)."""
    r = subprocess.run(
        ["docker", "exec", "docker-db_postgres-1",
         "psql", "-U", "postgres", "-d", "dify", "-At", "-c", sql],
        capture_output=True, text=True, check=True,
    )
    return r.stdout.strip()


def get_console_token() -> str:
    """Return a valid console Bearer token from the personal_access_tokens table."""
    rows = _psql(
        f"SELECT token FROM personal_access_tokens "
        f"WHERE tenant_id='{TENANT_ID}' "
        f"ORDER BY last_used_at DESC NULLS LAST LIMIT 1;"
    )
    if not rows:
        raise RuntimeError("No personal access token found — create one in Dify Settings first.")
    return rows.strip()


def api(method: str, path: str, token: str, body: dict | None = None) -> dict:
    url = f"{DIFY_BASE}/console/api{path}"
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body else None
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {e.reason}: {body_text[:400]}") from e


def main() -> None:
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    print(f"graph loaded: nodes={len(graph['nodes'])} edges={len(graph['edges'])}")

    token = get_console_token()

    # --- Read existing draft to get current workflow structure
    draft = api("GET", f"/apps/{APP_ID}/workflows/draft", token)
    existing_graph = draft.get("graph") or {}

    # --- Build the DSL update payload: preserve app-level workflow settings,
    #     replace graph.nodes and graph.edges with the new canvas
    new_graph = {
        **existing_graph,
        "nodes": graph["nodes"],
        "edges": graph["edges"],
        "viewport": graph.get("viewport", existing_graph.get("viewport", {})),
    }

    update_payload = {
        "graph": new_graph,
        # preserve existing features, environment_variables, conversation_variables if present
        "features": draft.get("features", {}),
        "environment_variables": draft.get("environment_variables", []),
        "conversation_variables": draft.get("conversation_variables", []),
    }

    result = api("POST", f"/apps/{APP_ID}/workflows/draft", token, update_payload)
    wf_id = result.get("id") or result.get("workflow_id") or "(no id returned)"
    print(f"draft updated — workflow id: {wf_id}")
    print("Open http://localhost/app/{}/workflow to verify.".format(APP_ID))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
