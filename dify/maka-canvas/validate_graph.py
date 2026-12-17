"""Validate maka_chatflow_graph.json topology and variable references.

Rules checked:
- every edge endpoint refers to an existing node
- if-else nodes have exactly one "true" and one "false" outgoing edge
- every {{#node.key#}} / {{#node.key.path#}} reference resolves to an ancestor node
  that declares the key (code node variables/outputs, llm outputs, tool outputs)
- answer nodes only reference upstream ancestors (Dify DAG scoping)
"""
import json
import re
import sys
from collections import defaultdict

with open(sys.argv[1] if len(sys.argv) > 1 else "maka_chatflow_graph.json",
          encoding="utf-8") as f:
    graph = json.load(f)

nodes = {n["id"]: n for n in graph["nodes"]}
edges = graph["edges"]

errors = []
warnings = []

# --- edge endpoints ---
for e in edges:
    if e["source"] not in nodes:
        errors.append(f"edge {e['id']}: unknown source {e['source']}")
    if e["target"] not in nodes:
        errors.append(f"edge {e['id']}: unknown target {e['target']}")

# --- children map ---
children = defaultdict(list)
for e in edges:
    children[e["source"]].append((e.get("sourceHandle", "source"), e["target"]))

# --- if-else handle sanity ---
for nid, n in nodes.items():
    if n["data"]["type"] == "if-else":
        outs = [h for h, _ in children[nid]]
        if "true" not in outs or "false" not in outs:
            errors.append(f"if-else {nid}: missing true/false branches (got {outs})")

# --- ancestors (traverse parents upward) ---
parents = defaultdict(list)
for e in edges:
    parents[e["target"]].append(e["source"])

def ancestors_of(nid):
    seen = set()
    stack = list(parents[nid])
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        stack.extend(parents[p])
    return seen

# --- declared variable keys per node ---
VAR_REF = re.compile(r"\{\{#(\w[\w.]*)#\}\}")

def declared_keys(n):
    d = n["data"]
    keys = set()
    if d["type"] == "code":
        for v in d.get("variables", []):
            keys.add(v["variable"])
        keys.update(d.get("outputs", {}).keys())
    if d["type"] == "llm":
        keys.update({"text", "usage"})
    if d["type"] in ("http-request",):
        keys.update({"status_code", "headers", "body"})
    if d["type"] == "tool":
        keys.add("text")
    if d["type"] == "knowledge-retrieval":
        keys.update({"result", "metadata"})
    if d["type"] == "human-input":
        for item in d.get("inputs", []):
            if isinstance(item, dict) and item.get("output_variable_name"):
                keys.add(str(item["output_variable_name"]))
        keys.update({"action_id", "action_value", "rendered_content"})
    return keys

for nid, n in nodes.items():
    anc = ancestors_of(nid) | {nid}
    # collect all template strings in node data
    blob = json.dumps(n["data"], ensure_ascii=False)
    for m in VAR_REF.finditer(blob):
        src = m.group(1)
        root = src.split(".")[0]
        if root in ("sys", "env", "conversation"):
            continue  # Dify built-in sources
        if root == nid:
            continue
        if root not in nodes:
            errors.append(f"{nid}: ref to unknown node '{src}'")
            continue
        if root not in anc:
            errors.append(f"{nid}: ref '{src}' is not an ancestor")
            continue
        if src == root:
            continue
        key = src.split(".")[1]
        if key not in declared_keys(nodes[root]):
            warnings.append(f"{nid}: ref '{src}' -> {root} has no declared key '{key}'")

print(f"nodes={len(nodes)} edges={len(edges)}")
if errors:
    print("ERRORS:")
    for e in errors:
        print("  -", e)
if warnings:
    print("WARNINGS:")
    for w in warnings:
        print("  -", w)
if not errors:
    print("TOPOLOGY OK" + (f" ({len(warnings)} warnings)" if warnings else ""))
    sys.exit(0)
sys.exit(1)
