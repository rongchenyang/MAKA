"""Import the rebuilt canvas graph into Dify's workflow DRAFT row, in-postgres.

Why direct DB: the console API needs an interactive login we cannot replay, and
`personal_access_tokens` stores only digests.  The draft row (workflows.version
= 'draft') is plain JSON text; we merge our nodes/edges into it, preserving any
other top-level keys Dify stores there, then write it back with base64 so no
SQL quoting is involved.

After running: open http://localhost/app/<APP_ID>/workflow, check the canvas,
then click 发布 (Publish) to promote the draft to the live version.
"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH_PATH = ROOT / "dify" / "maka-canvas" / "maka_chatflow_graph.json"
DRAFT_WORKFLOW_ID = "c517f39d-ce86-48e7-91dd-a399757929af"

PSQL = ["docker", "exec", "docker-db_postgres-1",
        "psql", "-U", "postgres", "-d", "dify", "-At"]


def run(cmd: list[str], text: str | None = None) -> str:
    r = subprocess.run(cmd, input=text, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace"))
    return r.stdout.decode("utf-8", errors="strict")


def main() -> None:
    new_graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    print(f"new canvas: nodes={len(new_graph['nodes'])} edges={len(new_graph['edges'])}")

    old = run(PSQL + ["-c", f"SELECT graph FROM workflows WHERE id='{DRAFT_WORKFLOW_ID}';"])
    old = old.strip()
    if not old.startswith("{"):
        raise RuntimeError(f"unexpected graph payload head: {old[:80]!r}")
    old_graph = json.loads(old)
    kept_keys = [k for k in old_graph if k not in ("nodes", "edges", "viewport")]
    print("preserving draft graph keys:", kept_keys)

    merged = dict(old_graph)
    merged["nodes"] = new_graph["nodes"]
    merged["edges"] = new_graph["edges"]
    merged["viewport"] = new_graph.get(
        "viewport", old_graph.get("viewport", {"x": 0, "y": 0, "zoom": 0.5}))

    payload = json.dumps(merged, ensure_ascii=False, separators=(",", ":"))
    b64 = base64.b64encode(payload.encode("utf-8")).decode("ascii")
    sql = (
        "UPDATE workflows SET graph = convert_from(decode('%s','base64'),'UTF8'), "
        "updated_at = CURRENT_TIMESTAMP WHERE id = '%s';\n"
        % (b64, DRAFT_WORKFLOW_ID)
    )

    tmp_out = ROOT / "scripts" / "_up_canvas.sql"
    tmp_out.write_text(sql, encoding="utf-8")
    run(["docker", "cp", str(tmp_out), "docker-db_postgres-1:/tmp/up_canvas.sql"])
    out = run(PSQL + ["-f", "/tmp/up_canvas.sql"])
    if "UPDATE 1" not in out:
        raise RuntimeError(f"update did not affect exactly one row: {out!r}")

    verify = run(PSQL + ["-c",
                         f"SELECT length(graph) FROM workflows WHERE id='{DRAFT_WORKFLOW_ID}';"])
    print(f"draft updated; new graph length: {verify.strip()}")
    tmp_out.unlink(missing_ok=True)
    print("OK — open the canvas in Dify, verify, then Publish (发布) the draft.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
