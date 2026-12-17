"""Insert Dify Human Input nodes into the MAKA canvas.

Every CRA-accepted recommendation pauses for a genuine human approval before the
final answer is emitted (paper section 3.4, human-in-the-loop).  The three human
input nodes cover the AA, AA-revise and KGA paths.  Rejection is never silently
treated as acceptance: each reject handle goes to its own "human rejected"
answer node and asks a human to handle the case.

Run after build_canvas.py:  python scripts/add_human_input_nodes.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANVAS = ROOT / "dify" / "maka-canvas" / "maka_chatflow_graph.json"

# Fixed UUIDs keep regenerated graphs byte-stable and satisfy Dify's
# DeliveryMethod.id (uuid.UUID) while still being enabled for the web app.
DELIVERY_IDS = {
    "human_input_aa": "6f2d4f4e-1d7a-4a2f-9e3b-0f9b2d7c7a01",
    "human_input_aa2": "6f2d4f4e-1d7a-4a2f-9e3b-0f9b2d7c7a02",
    "human_input_kga": "6f2d4f4e-1d7a-4a2f-9e3b-0f9b2d7c7a03",
}


def _node(nid: str, x: int, y: int, data: dict) -> dict:
    return {
        "id": nid,
        "type": "custom",
        "position": {"x": x, "y": y},
        "positionAbsolute": {"x": x, "y": y},
        "width": 244,
        "height": 98,
        "selected": False,
        "sourcePosition": "right",
        "targetPosition": "left",
        "zIndex": 0,
        "data": data,
    }


def _edge(eid: str, src: str, tgt: str, sh: str, st: str, tt: str) -> dict:
    return {
        "id": eid,
        "source": src,
        "target": tgt,
        "sourceHandle": sh,
        "targetHandle": "target",
        "type": "custom",
        "zIndex": 0,
        "selected": False,
        "data": {"sourceType": st, "targetType": tt,
                 "isInIteration": False, "isInLoop": False},
    }


def _human_input_data(title: str, form_content: str, node_key: str) -> dict:
    return {
        "type": "human-input",
        "title": title,
        "desc": "human-in-the-loop approval of the CRA decision (paper 3.4)",
        "form_content": form_content,
        "inputs": [
            {
                "type": "paragraph",
                "output_variable_name": "reviewer_comment",
                "default": {"type": "constant", "value": "", "selector": []},
            }
        ],
        "user_actions": [
            {"id": "approve", "title": "通过", "button_style": "primary"},
            {"id": "reject", "title": "驳回", "button_style": "default"},
        ],
        "timeout": 24,
        "timeout_unit": "hour",
        "delivery_methods": [
            {"id": DELIVERY_IDS[node_key], "type": "webapp", "enabled": True}
        ],
        "isInIteration": False,
        "isInLoop": False,
    }


def _form(candidate_ref: str, issues_ref: str, extra: str = "") -> str:
    return (
        "## 人工复核（Human-in-the-loop）\n\n"
        "评审智能体已经通过候选答案，请人工确认后再输出最终答复。\n\n"
        "**候选答案**\n\n"
        f"{{{{#{candidate_ref}#}}}}\n\n"
        "**CRA 规则检查发现（`[]` 表示未发现问题）**\n\n"
        f"{{{{#{issues_ref}#}}}}\n\n"
        + extra
        + "**人工备注**（可选）：{{#$output.reviewer_comment#}}"
    )


def _answer_node(nid: str, x: int, y: int, title: str, answer: str) -> dict:
    return _node(nid, x, y, {
        "type": "answer",
        "title": title,
        "desc": "",
        "answer": answer,
        "variables": [],
    })


def main() -> None:
    g = json.loads(CANVAS.read_text(encoding="utf-8"))
    node_ids = {n["id"] for n in g["nodes"]}
    existing_hi = [n for n in g["nodes"] if n.get("data", {}).get("type") == "human-input"]
    if existing_hi:
        raise SystemExit(
            "canvas already contains human-input nodes; start from build_canvas.py "
            "output or remove them before re-running"
        )

    # 1) drop the old accept edges that are replaced by human review --------
    drop = {
        "if_cra-answer_accept",
        "if_cra2-answer2_accept",
        "if_cra_kga-answer_kga_accept",
    }
    before = len(g["edges"])
    g["edges"] = [e for e in g["edges"] if e["id"] not in drop]
    print(f"edges: {before} -> {len(g['edges'])} (removed {before - len(g['edges'])})")

    # 2) add the three human-input nodes ------------------------------------
    g["nodes"].append(_node(
        "human_input_aa", 6200, -300,
        _human_input_data(
            "人工复核 · AA 路径（论文 §3.4）",
            _form("code_synth_parse.answer", "code_cra_parse.issues_json",
                  "**AA 计划工具序列**：{{#code_aa_parse.calls_text#}}\n\n"
                  "**实际 MCP 执行步骤**：{{#code_plan_result.steps_text#}}\n\n"),
            "human_input_aa",
        ),
    ))
    g["nodes"].append(_node(
        "human_input_aa2", 10700, -200,
        _human_input_data(
            "人工复核 · revise 路径（论文 §3.4）",
            _form("code_synth2_parse.answer", "code_cra2_parse.issues_json",
                  "**AA 修复后计划序列**：{{#code_aa2_parse.calls_text#}}\n\n"
                  "**实际 MCP 执行步骤**：{{#code_plan_result2.steps_text#}}\n\n"),
            "human_input_aa2",
        ),
    ))
    g["nodes"].append(_node(
        "human_input_kga", 5300, 150,
        _human_input_data(
            "人工复核 · KGA 路径（论文 §3.4）",
            _form("code_synth_kga_parse.answer", "code_cra_kga_parse.issues_json",
                  "**知识库检索候选**：{{#code_kb_claims.n_evidence#}} 条\n\n"),
            "human_input_kga",
        ),
    ))

    # 3) move the approve answers and add dedicated reject answers ---------
    moves = {
        "answer_accept": (7000, -360),
        "answer2_accept": (11400, -260),
        "answer_kga_accept": (6100, 80),
    }
    for n in g["nodes"]:
        if n["id"] in moves:
            x, y = moves[n["id"]]
            n["position"] = {"x": x, "y": y}
            n["positionAbsolute"] = {"x": x, "y": y}

    g["nodes"].append(_answer_node(
        "answer_human_rejected_aa", 7000, -220,
        "直接回复 · 人工否决（AA 路径）",
        "**人工评审未通过（rejected）**：CRA 已通过候选结论，但人工评审否决，"
        "未采纳该结果，已转人工处理。\n\n"
        "- 人工备注：{{#human_input_aa.reviewer_comment#}}\n"
        "- CRA 意见：{{#code_cra_parse.issues_json#}}\n"
        "- 未采纳的候选答案：{{#code_synth_parse.answer#}}",
    ))
    g["nodes"].append(_answer_node(
        "answer_human_rejected_aa2", 11400, -120,
        "直接回复 · 人工否决（revise 路径）",
        "**人工评审未通过（rejected）**：复审后的候选结论被人工否决，"
        "未采纳该结果，已转人工处理。\n\n"
        "- 人工备注：{{#human_input_aa2.reviewer_comment#}}\n"
        "- CRA 意见：{{#code_cra2_parse.issues_json#}}\n"
        "- 未采纳的候选答案：{{#code_synth2_parse.answer#}}",
    ))
    g["nodes"].append(_answer_node(
        "answer_human_rejected_kga", 6100, 240,
        "直接回复 · 人工否决（KGA 路径）",
        "**人工评审未通过（rejected）**：知识库路径的候选结论被人工否决，"
        "未采纳该结果，已转人工处理。\n\n"
        "- 人工备注：{{#human_input_kga.reviewer_comment#}}\n"
        "- CRA 意见：{{#code_cra_kga_parse.issues_json#}}\n"
        "- 未采纳的候选答案：{{#code_synth_kga_parse.answer#}}",
    ))

    # 4) wire approve / reject handles -------------------------------------
    g["edges"] += [
        _edge("if_cra-human_input_aa", "if_cra", "human_input_aa", "true",
              "if-else", "human-input"),
        _edge("human_input_aa-answer_accept", "human_input_aa", "answer_accept",
              "approve", "human-input", "answer"),
        _edge("human_input_aa-answer_human_rejected_aa", "human_input_aa",
              "answer_human_rejected_aa", "reject", "human-input", "answer"),

        _edge("if_cra2-human_input_aa2", "if_cra2", "human_input_aa2", "true",
              "if-else", "human-input"),
        _edge("human_input_aa2-answer2_accept", "human_input_aa2", "answer2_accept",
              "approve", "human-input", "answer"),
        _edge("human_input_aa2-answer_human_rejected_aa2", "human_input_aa2",
              "answer_human_rejected_aa2", "reject", "human-input", "answer"),

        _edge("if_cra_kga-human_input_kga", "if_cra_kga", "human_input_kga", "true",
              "if-else", "human-input"),
        _edge("human_input_kga-answer_kga_accept", "human_input_kga",
              "answer_kga_accept", "approve", "human-input", "answer"),
        _edge("human_input_kga-answer_human_rejected_kga", "human_input_kga",
              "answer_human_rejected_kga", "reject", "human-input", "answer"),
    ]

    # 5) surface the reviewer comment in the accepted answers --------------
    comment_refs = {
        "answer_accept": "human_input_aa",
        "answer2_accept": "human_input_aa2",
        "answer_kga_accept": "human_input_kga",
    }
    for n in g["nodes"]:
        if n["id"] in comment_refs:
            hi = comment_refs[n["id"]]
            old = n["data"].get("answer", "").rstrip()
            n["data"]["answer"] = (
                old
                + "\n\n---\n**人工复核**：通过"
                + f" | 备注：{{{{#{hi}.reviewer_comment#}}}}"
            )

    CANVAS.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")
    hi_final = [n["id"] for n in g["nodes"] if n.get("data", {}).get("type") == "human-input"]
    print(f"nodes: {len(g['nodes'])}  edges: {len(g['edges'])}")
    print(f"human-input nodes added: {hi_final}")
    assert set(hi_final) <= {n["id"] for n in g["nodes"]}
    assert node_ids.isdisjoint(set(hi_final))


if __name__ == "__main__":
    main()
