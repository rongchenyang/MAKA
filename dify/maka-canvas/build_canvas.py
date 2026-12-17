"""Build the MAKA four-agent Chatflow draft graph (Dify 1.21) for the "MAKA 复现问答" app.

The canvas mirrors the paper's eight-step loop (Figure 1, arXiv:2605.04003v1):

    Start q_t -> CA (pi_C routing, Eq. 1) -> branch
      AA path:  AA outputs a dynamic plan tau_{1:K} (calls + required_outputs)
                -> one MCP execute_plan tool dynamically executes the selected
                Table-2 tools in order, resolving $from bindings -> CA synthesis (step 5/6)
                -> CRA review d_t (Eq. 2) -> accept | revise (loop back to AA)
                | escalate (human handoff)
      KGA path: retrieval from the Dify knowledge base (4 papers, overlapping
                sliding-window chunks 1000/500, 256-d lexical embeddings)
                -> evidence-linked claims -> CA synthesis -> CRA -> accept/escalate

Every LLM node uses the bridge's `maka-agent` preset (LLM completion driven by the
<task_json> block in the prompt); AA has access to the full 17-tool catalogue.  The
executor is a single MCP tool bound to the bridge's endpoint, so the selected Table-2
tools really run through the bridge registry and their outputs flow into the answer.

Run:  python build_canvas.py   -> writes maka_chatflow_graph.json
"""

from __future__ import annotations

import json
import os
from pathlib import Path

OUT = Path(__file__).with_name("maka_chatflow_graph.json")

# Tool calls inside Dify containers go out through the squid ssrf_proxy.  Squid
# resolves host.docker.internal to Docker Desktop's IPv6 ULA (which has no route
# in containers) and does not fall back, so the MCP server must be registered in
# the console with this literal IPv4 host gateway.  LLM nodes do not traverse
# squid (provider client goes direct) and keep host.docker.internal in their
# Dify-side provider credential.
BRIDGE = "http://192.168.65.254:8800"
MODEL_PROVIDER = "langgenius/openai_api_compatible/openai_api_compatible"
AGENT_MODEL = "maka-agent"
API_KEY = "maka-dev-key"

# The Dify knowledge base built from the reproduction's own corpus (references
# [38]-[41], chunked with the paper's overlapping sliding window 1000/500 and
# embedded with the 256-d lexical embedder).  The KGA path retrieves from it.
DATASET_ID = "aa205d2e-a2cc-4cfd-ac30-147eb037b6c5"
DATASET_NAME = "MAKA 论文知识库（Ti-6Al-4V 四篇文献）"
KB_TOP_K = 24          # paper top_k0 (initial recall)
KB_SCORE_THRESHOLD = None  # adaptive threshold tau = mu + 2 sigma is applied by MAKA, not Dify

# Filled in after the MCP server is registered in the console (Tools -> MCP):
# the row's server_identifier is what tool nodes persist as provider_id.  The
# generator refuses to run without it so a stale canvas is never produced.
MCP_SERVER_IDENTIFIER = os.environ.get("MAKA_MCP_SERVER_IDENTIFIER", "").strip()
MCP_PROVIDER_NAME = "MAKA Table-2 工具库"
MCP_PLUGIN_ID = "langgenius/mcp_streamable_http"

W = 241

GOLD_PLAN = [
    ["compute_inspection_pairs", {"pair_keys": None}],
    ["rb_compute_average", {"pair_keys": None}],
    ["rb_compute_std_dev", {"pair_keys": None}],
    ["rb_compute_wear_drift", {"pair_keys": None}],
    ["rb_compute_pair_tool_comp", {"pair_keys": None}],
]


# ---------------------------------------------------------------- node builders
def node(nid: str, x: int, y: int, data: dict, height: int = 87) -> dict:
    return {
        "id": nid,
        "type": "custom",
        "position": {"x": x, "y": y},
        "positionAbsolute": {"x": x, "y": y},
        "width": W,
        "height": height,
        "selected": False,
        "sourcePosition": "right",
        "targetPosition": "left",
        "zIndex": 0,
        "data": data,
    }


def start_node(x: int, y: int) -> dict:
    return node("start", x, y, {
        "type": "start",
        "title": "开始 · 用户提问（步骤 1）",
        "desc": "用户以自然语言提问，例如：pair 2+17 的 average 与 std deviation 是多少？",
        "variables": [],
    }, height=72)


def llm_node(nid: str, x: int, y: int, title: str, system: str, user: str,
             desc: str = "") -> dict:
    return node(nid, x, y, {
        "type": "llm",
        "title": title,
        "desc": desc,
        "model": {
            "provider": MODEL_PROVIDER,
            "name": AGENT_MODEL,
            "mode": "chat",
            "completion_params": {"temperature": 0},
        },
        "model_selector": None,
        "prompt_template": [
            {"role": "system", "text": system},
            {"role": "user", "text": user},
        ],
        "context": {"enabled": False, "variable_selector": []},
        "memory": {
            "query_prompt_template": "{{#sys.query#}}\n\n{{#sys.files#}}",
            "window": {"size": 10, "enabled": False},
            "role_prefix": {"user": "", "assistant": ""},
        },
        "vision": {"enabled": False},
    })


def code_node(nid: str, x: int, y: int, title: str, code: str, variables: list,
              outputs: dict, desc: str = "") -> dict:
    return node(nid, x, y, {
        "type": "code",
        "title": title,
        "desc": desc,
        "variables": variables,
        "code_language": "python3",
        "code": code,
        "outputs": outputs,
    })


def _tool_param(variable_selector: list) -> dict:
    return {"type": "variable", "value": variable_selector}


def mcp_tool_node(nid: str, x: int, y: int, title: str, tool: str,
                  parameters: dict, desc: str = "") -> dict:
    """One MCP tool node: provider_id is the console-registered server_identifier."""
    return node(nid, x, y, {
        "type": "tool",
        "title": title,
        "desc": desc,
        "provider_id": MCP_SERVER_IDENTIFIER,
        "provider_type": "mcp",
        "provider_name": MCP_PROVIDER_NAME,
        "plugin_id": MCP_PLUGIN_ID,
        "tool_name": tool,
        "tool_label": tool,
        "tool_description": desc,
        "tool_parameters": parameters,
        "tool_configurations": {},
        "tool_node_version": "2",
    })


def knowledge_retrieval_node(nid: str, x: int, y: int, title: str,
                             query_selector: list, dataset_ids: list,
                             top_k: int, desc: str = "") -> dict:
    """Classic knowledge-retrieval node bound to the Dify knowledge base."""
    return node(nid, x, y, {
        "type": "knowledge-retrieval",
        "title": title,
        "desc": desc,
        "query_variable_selector": query_selector,
        "dataset_ids": dataset_ids,
        "retrieval_mode": "multiple",
        "multiple_retrieval_config": {
            "top_k": top_k,
            "score_threshold": KB_SCORE_THRESHOLD,
            "reranking_mode": "weighted_score",
            "reranking_enable": False,
            "reranking_model": None,
            "weights": {
                "weight_type": "customized",
                "vector_setting": {
                    "vector_weight": 0.7,
                    "embedding_provider_name": MODEL_PROVIDER,
                    "embedding_model_name": "maka-embed",
                },
                "keyword_setting": {"keyword_weight": 0.3},
            },
        },
        "metadata_filtering_mode": "disabled",
    }, height=105)


_STRING_OPS = {"=": "is", "≠": "is not"}


def if_else_node(nid: str, x: int, y: int, title: str, var_selector: list,
                 comparison: str, value: str, desc: str = "") -> dict:
    return node(nid, x, y, {
        "type": "if-else",
        "title": title,
        "desc": desc,
        "_targetBranches": [
            {"id": "true", "name": "IF"},
            {"id": "false", "name": "ELSE"},
        ],
        "cases": [
            {
                "case_id": "true",
                "logical_operator": "and",
                "conditions": [{
                    "id": f"{nid}_cond",
                    "varType": "string",
                    "variable_selector": var_selector,
                    "comparison_operator": _STRING_OPS.get(comparison, comparison),
                    "value": value,
                }],
            },
        ],
        "isInIteration": False,
        "isInLoop": False,
    })


def answer_node(nid: str, x: int, y: int, title: str, answer: str, desc: str = "") -> dict:
    return node(nid, x, y, {
        "type": "answer",
        "title": title,
        "desc": desc,
        "answer": answer,
        "variables": [],
    }, height=101)


# ---------------------------------------------------------------- shared snippets
SYSTEM_CA = (
    "你是 MAKA 的中央智能体（Central Agent，论文 §3.1）。你不直接回答加工问题，而是："
    "1) 把用户查询归一化为指令 q̃ₜ；2) 选择下游智能体（AA 分析智能体或 KGA 知识图谱智能体）；"
    "3) 给出本次路由有效的判定条件。"
    "你只输出一个合法的 JSON 对象，schema 固定为（字段名和字符串值均用英文双引号）："
    '{"agent_id": "analysis", "instruction": "<归一化指令>", '
    '"tool_categories": ["<需要的工具类别>"]}。'
    'agent_id 只能是字符串 "analysis" 或字符串 "knowledge_graph"，不能是其他值。'
    "涉及数值计算、统计或测量的查询选 analysis，纯文献检索类查询选 knowledge_graph。"
    "禁止输出任何解释、前言、```代码块``` 或 markdown，只输出一个 JSON 对象。"
)
SYSTEM_AA = (
    "你是 MAKA 的分析智能体（Analysis Agent，论文 §3.2）。给定归一化指令，你从工具库 T "
    "中选择有限且充分的工具调用序列，按依赖顺序执行，得到每步工具输出。"
    "你只输出一个合法的 JSON 对象，schema 固定为（字段名和字符串值均用英文双引号）："
    '{"calls": [["<工具标识符>", {"<参数名>": <参数值>}]], '
    '"required_outputs": ["<最终答案必须引用的输出键>"]}。'
    "每个调用是 [工具标识符, 参数对象] 两元素数组，工具标识符必须取自工具库 T；"
    "参数必须来自 query、归一化指令或此前工具输出，不得凭空编造；若某参数依赖前一步输出，"
    '使用 {"$from": <步骤号>, "key": "<输出键>"} 绑定（步骤号从 1 开始）。'
    "按问题选择最少但足够的工具；需要数值推导时必须先调用其依赖工具。"
    "required_outputs 只填最终答案需要引用的输出键，从工具目录的 outputs 中选择；"
    "不要填 claims、evidence_ids、query、pair_keys、parts、source、target_part、"
    "tilt_convention、bounded_keys、ddof、N 等证据/元数据键。"
    "若用户要求论文中的漂移/让刀补偿，使用补偿链路：rb_compute_pathing_dev → "
    "rb_compute_wear_drift → rb_compute_residual_systematic → "
    "rb_compute_attribution_fractions → rb_compute_pair_tool_comp，并在最后一步传 "
    'source="drift"、w_drift_in 绑定到 rb_compute_wear_drift 步骤的输出 w_drift_in；'
    "用户给出 parts/target_part 或倾角约定时必须传入。"
    "禁止输出任何解释、前言、```代码块``` 或 markdown，不要输出 answer 字段，不写加工结论。"
)
SYSTEM_KGA = (
    "你是 MAKA 的知识图谱智能体（Knowledge Graph Agent，论文 §3.3）。你只依据从 Dify 知识库"
    "《MAKA 论文知识库（Ti-6Al-4V 四篇文献）》检索出的分块作答——该知识库用论文 §4.3 的重叠滑动"
    "窗口（≤1000 字符窗口、500 字符重叠）切分参考文献 [38]-[41]，并为每一条回传的表述引用分块编号"
    "（如 ref38_cutting_temperature_rsm.md#chunk3）。"
    "你只输出一个合法的 JSON 对象，schema 固定为（字段名和字符串值均用英文双引号）："
    '{"answer": "<证据化回答>", "literature_claims": ["<来自分块的表述>"], '
    '"cited_evidence_ids": ["<分块编号>"]}。'
    "literature_claims 必须逐条对应 cited_evidence_ids 中的分块编号，不得编造编号。"
    "禁止输出任何解释、前言、```代码块``` 或 markdown，只输出一个 JSON 对象。"
)
SYSTEM_SYNTH = (
    "你是 MAKA 的中央智能体，负责整合与综合候选答案（步骤 5/6）。只报告出现在给定工具输出中的量，"
    "任何来自知识图谱的表述都要引用检索到的三元组编号。"
    "你只输出一个合法的 JSON 对象，schema 固定为（字段名和字符串值均用英文双引号）："
    '{"answer": "<候选答案>", "cited_outputs": ["<引用的工具输出标识>"], '
    '"missing_outputs": ["<缺失的必需输出>"], '
    '"ungrounded_claims": ["<没有出处的表述>"], '
    '"literature_claims": ["<来自知识图谱的表述>"], '
    '"cited_evidence_ids": ["<三元组/分块编号>"]}。'
    "cited_outputs 只填任务 task_json 中 computed 的实际键名（如 mean_per_pair_in、"
    "std_per_pair_in、w_drift_in、Trc_in、Tlc_in、claims），不要填论文符号。"
    "answer 中的每个数值都必须出现在给定工具输出中；不得编造测量值或文献表述。"
    "数值保留 6 位小数并注明单位（偏差/补偿量单位为 in，倾角单位为 °）。"
    "禁止输出任何解释、前言、```代码块``` 或 markdown，只输出一个 JSON 对象。"
)
SYSTEM_CRA = (
    "你是 MAKA 的评审智能体（Critic Agent，论文 §3.4）。你对候选答案执行四类检查："
    "(i) 意图对齐；(ii) 工具落地完整性（每个数值必须映射到 AA 工具输出标识）；"
    "(iii) 证据落地（文献/约束性表述必须引用检索到的三元组）；(iv) 安全与有效性界限。"
    "决策只能是三个英文字符串之一：accept、revise、escalate，见方程 (2)。"
    "你只输出一个合法的 JSON 对象，schema 固定为（字段名和字符串值均用英文双引号）："
    '{"decision": "accept", "issues": ["<问题描述>"], "budget_remaining": 4}。'
    'decision 只能是字符串 "accept"、"revise" 或 "escalate"，不能是其他值。'
    "issues 为空数组时 decision 必须是 accept；budget_remaining 从 task_json 的 "
    "critique_budget_L 减去 n_revise 得出，耗尽时 decision 必须是 escalate。"
    "规则级检查 findings 为空，且候选结构化字段 missing_outputs/ungrounded_claims 均为空、"
    "cited_outputs 不为空时，不得臆造工具未映射问题；以规则级检查结果为准。"
    "禁止输出任何解释、前言、```代码块``` 或 markdown，只输出一个 JSON 对象。"
)

CATALOGUE = (
    "工具库 T（17 个工具；required/optional 为参数，outputs 为该工具产生的输出键）：\n"
    "- compute_inspection_pairs [data_loading] — 装载扫描测量数据，构建压力面/吸力面的配对统计量。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end; outputs: pair_keys, parts, n_pairs, n_parts, v_combined, s_per_surface, delta_pressure, delta_suction\n"
    "- fetch_inspection_slices [data_loading] — 返回指定的检测数据子集，并缓存归一化后的表示。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, normalize=False; outputs: pair_keys, parts, s_per_surface, normalized, shape\n"
    "- rb_compute_values [statistics_indexing] — 按选定聚合方式计算每个配对键的数值。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, aggregate='mean', axis=1, field='s_per_surface'; outputs: aggregate, labels, values, units\n"
    "- rb_compute_average [statistics_indexing] — 计算每个配对键、每个零件各表面的平均偏差。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, field='s_per_surface'; outputs: pair_keys, mean_per_pair_in, mean_per_part_in, grand_mean_in, s_bar_k\n"
    "- rb_compute_std_dev [statistics_indexing] — 计算每个配对键、每个零件的偏差离散度（标准差）。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, field='s_per_surface', ddof=1; outputs: pair_keys, std_per_pair_in, std_per_part_in, ddof\n"
    "- rb_compute_level [statistics_indexing] — 为每个配对键分配展向层位索引。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end; outputs: pair_keys, levels, level_names, groups\n"
    "- rb_compute_position_in_level [statistics_indexing] — 为每个配对键分配层内位置索引。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end; outputs: pair_keys, levels, positions\n"
    "- rb_compute_pathing_dev [pathing_projection] — 将 RMVM 路径跟踪误差投影到检测键上，返回 p_k = v_k/2。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in; outputs: pair_keys, v_pathing_combined_in, p_pathing_in, sfm, feed_per_tooth_in, spindle_rpm, feed_rate_ipm\n"
    "- rb_compute_wear_drift [drift_variability_proxies] — 用最小二乘拟合漂移斜率 b_k，并给出漂移幅值 w_k^d。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in; outputs: pair_keys, b_drift_in_per_part, w_drift_in, u_bar_in, n_tilde, N, u_nonpathing\n"
    "- rb_compute_process_variability [drift_variability_proxies] — 计算残差离散度 w_k^eps（要求 N >= 3）。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in; outputs: pair_keys, w_eps_in, eps, N\n"
    "- rb_compute_residual_systematic [drift_variability_proxies] — 计算基线系统项 c_k 以及目标位置 n* 处的残差。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in, target_part; outputs: pair_keys, c_baseline_in, target_part, s_hat_in, residual_systematic_in, residual_systematic_signed_in, s_bar_in\n"
    "- rb_compute_attribution_fractions [attribution_metrics] — 计算稳定归因分数 phi^p、phi^c、phi^d 与 psi^w。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in, target_part; outputs: pair_keys, phi_pathing, phi_compliance, phi_drift, psi_variability, a_k_in, target_part, epsilon_floor, low_confidence_keys\n"
    "- rb_compute_radius_offset [compensation_geometry] — 计算固定倾角补偿的径向分量 t_{r,k}。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in, target_part, source='uncompensated_total', w_drift_in, residual_systematic_signed_in, tilt_deg=25.0, tilt_convention='paper_text', max_radius_offset_in=0.005, max_length_offset_in=0.01; outputs: pair_keys, delta_in, t_radial_in, source, target_part, tilt_convention\n"
    "- rb_compute_tool_length [compensation_geometry] — 计算固定倾角补偿的轴向分量 t_{l,k}。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in, target_part, source='uncompensated_total', w_drift_in, residual_systematic_signed_in, tilt_deg=25.0, tilt_convention='paper_text', max_radius_offset_in=0.005, max_length_offset_in=0.01; outputs: pair_keys, delta_in, t_length_in, source, target_part, tilt_convention\n"
    "- rb_compute_pair_tool_comp [compensation_geometry] — 计算每个配对键的完整补偿向量 t_k = [t_{r,k}, t_{l,k}]^T。 required: none; optional: pair_keys, pair_start, pair_end, parts, part_start, part_end, p_pathing_in, target_part, source='uncompensated_total', w_drift_in, residual_systematic_signed_in, tilt_deg=25.0, tilt_convention='paper_text', max_radius_offset_in=0.005, max_length_offset_in=0.01; outputs: pair_keys, t_vectors, Trc_in, Tlc_in, delta_in, theta_deg, tilt_convention, bounded_keys, target_part, source\n"
    "- kg_initial [knowledge_retrieval] — 初始化加工知识图谱 G_t，并报告图谱规模。 required: none; optional: path; outputs: n_triples, n_entities, n_relations, n_contexts, target_n_triples, target_n_entities, target_n_relations, embedding_dim, documents\n"
    "- kg_retrieve [knowledge_retrieval] — 按论文 §3.3 的检索算法，为查询检索上下文 c_t。 required: query; optional: path; outputs: query, evidence_ids, n_retrieved, p_prefilter, tau_floor, mu, sigma, used_fallback_top_k0, k_final, expanded_from, claims, source_documents\n"
)

CODE_PAIRS = '''import json
import re


def main(query: str) -> dict:
    found = re.findall(r"(?<!\\d)(\\d{1,2})\\+(\\d{1,3})(?!\\d)", query)
    keys = [f"{a}+{b}" for a, b in found]
    return {"pair_keys": keys, "pair_keys_json": json.dumps(keys)}
'''

CODE_SMALLTALK = '''import re


def main(query: str) -> dict:
    text = re.sub(r"[\\s\\u3000，。！？,.!?~～]+", "", (query or "").strip().lower())
    greetings = {
        "你好", "您好", "嗨", "在吗", "在不在", "早上好", "上午好", "下午好",
        "晚上好", "谢谢", "感谢", "再见", "hi", "hello", "hey", "thanks",
        "thankyou", "bye", "goodmorning", "goodafternoon", "goodevening",
    }
    return {"is_smalltalk": "yes" if text in greetings else "no"}
'''

CODE_CA_TASK = '''import json


def main(query: str) -> dict:
    task = {
        "kind": "route",
        "query": query,
        "state_summary": {
            "datasets": [{"identifier": "inspection_pairs.csv",
                          "meta": {"n_parts": 16, "n_pair_keys": 15}}],
            "knowledge_bases": [{"identifier": "MAKA 论文知识库（Ti-6Al-4V 四篇文献）",
                                 "meta": {"n_documents": 4, "n_chunks": 370,
                                          "top_k": 24}}],
        },
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''

CODE_CA_PARSE = '''import json


def main(text: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    return {
        "agent_id": d.get("agent_id", "analysis"),
        "instruction": d.get("instruction", ""),
        "categories": ", ".join(d.get("tool_categories", [])),
    }
'''

CODE_AA_TASK = '''import json


def main(query: str, instruction: str, pair_keys_json: str) -> dict:
    try:
        keys = json.loads(pair_keys_json or "[]")
    except Exception:
        keys = []
    task = {
        "kind": "plan",
        "mode": "maka",
        "attempt": 0,
        "question": query,
        "instruction": instruction,
        "selection_hint": {"pair_keys": keys},
        "dataset": {"name": "inspection_pairs.csv", "n_parts": 16, "n_pair_keys": 15},
        "required_outputs_required": True,
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''

CODE_AA_PARSE = '''import json


def main(text: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    calls = d.get("calls", []) if isinstance(d, dict) else []
    if not isinstance(calls, list):
        calls = []
    required = d.get("required_outputs", []) if isinstance(d, dict) else []
    if not isinstance(required, list):
        required = []
    required = [str(item) for item in required if item]
    names = [str(c[0]) if isinstance(c, list) and c else str(c) for c in calls]
    plan = {"calls": calls, "required_outputs": required}
    return {
        "calls_text": " → ".join(names),
        "calls_json": json.dumps(calls, ensure_ascii=False),
        "plan_json": json.dumps(plan, ensure_ascii=False),
        "required_outputs_json": json.dumps(required, ensure_ascii=False),
        "n_calls": len(calls),
    }
'''

CODE_EVIDENCE = '''import json


def _as_dict(body):
    # Dify 会把可解析为 JSON 的 MCP text 内容放进 json 数组输出
    if isinstance(body, list):
        body = body[0] if body else {}
    if isinstance(body, str):
        try:
            return json.loads(body)
        except Exception:
            return {}
    return body or {}


def main(body: dict) -> dict:
    # MCP 工具节点 json 输出 = execute_tool 序列化数组：
    # [{tool, ok, values, table: {columns, rows, n_rows}}]
    result = _as_dict(body)
    table = result.get("table") or {}
    columns = table.get("columns") or []
    rows = table.get("rows") or []
    if not columns:
        return {"claims_json": "[]", "claims_lines": "",
                "evidence_ids_json": "[]", "n_evidence": 0}
    idx = {c: i for i, c in enumerate(columns)}

    def col(row, name):
        i = idx.get(name)
        return row[i] if i is not None and i < len(row) else ""

    claims = [f"{col(r, 'ENTITY_1')} —[{col(r, 'RELATIONSHIP_TYPE')}]→ "
              f"{col(r, 'ENTITY_2')}。{col(r, 'RELATIONSHIP_DESCRIPTION')}"
              for r in rows[:3]]
    ids = []
    for r in rows[:3]:
        try:
            ids.append(int(r[idx["triple_id"]]))
        except (TypeError, ValueError, IndexError, KeyError):
            pass
    return {
        "claims_json": json.dumps(claims, ensure_ascii=False),
        "claims_lines": "\\n".join(claims),
        "evidence_ids_json": json.dumps(ids),
        "n_evidence": len(rows),
    }
'''

CODE_KB_CLAIMS = '''import json


def main(body) -> dict:
    # knowledge-retrieval 节点的 result 输出：Source 对象数组
    # {content, title, metadata: {document_name, segment_position, score, ...}}
    if isinstance(body, dict):
        body = body.get("result", body) if isinstance(body.get("result"), list) else [body]
    items = [it for it in (body or []) if isinstance(it, dict)]
    claims, ids = [], []
    for it in items[:8]:
        meta = it.get("metadata") or {}
        doc = meta.get("document_name") or it.get("title") or "?"
        pos = meta.get("segment_position")
        score = meta.get("score")
        ref = f"{doc}#chunk{pos}" if pos is not None else str(doc)
        content = " ".join((it.get("content") or "").split())[:600]
        score_s = f"{score:.4f}" if isinstance(score, (int, float)) else "?"
        claims.append(f"[{ref} | score={score_s}] {content}")
        ids.append(ref)
    return {
        "claims_json": json.dumps(claims, ensure_ascii=False),
        "claims_lines": "\\n\\n".join(claims),
        "evidence_ids_json": json.dumps(ids, ensure_ascii=False),
        "n_evidence": len(items),
    }
'''

CODE_PLAN_RESULT = '''import json


def _parse(body):
    if isinstance(body, list):
        body = body[0] if body else {}
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except Exception:
            return {}
    if isinstance(body, dict):
        if isinstance(body.get("content"), list):
            for part in body["content"]:
                if isinstance(part, dict) and isinstance(part.get("text"), str):
                    try:
                        parsed = json.loads(part["text"])
                    except Exception:
                        continue
                    if isinstance(parsed, dict):
                        return parsed
        if "steps" in body or "outputs" in body:
            return body
    return {}


def main(body) -> dict:
    d = _parse(body)
    steps = d.get("steps") or []
    outputs = d.get("outputs") or {}
    if not isinstance(outputs, dict):
        outputs = {}
    if not outputs:
        for step in steps:
            if isinstance(step, dict) and isinstance(step.get("values"), dict):
                outputs.update(step["values"])
    required = d.get("required_outputs") or []
    missing = d.get("missing_required") or []
    claims = outputs.get("claims") or []
    evidence = outputs.get("evidence_ids") or []
    if not isinstance(claims, list):
        claims = []
    if not isinstance(evidence, list):
        evidence = []
    summaries = []
    names = []
    for step in steps:
        if not isinstance(step, dict):
            continue
        summaries.append({
            "step": step.get("step"),
            "tool": step.get("tool"),
            "ok": step.get("ok"),
            "error": step.get("error"),
        })
        names.append(str(step.get("tool")))
    return {
        "steps_json": json.dumps(summaries, ensure_ascii=False),
        "steps_text": " → ".join(names),
        "outputs_json": json.dumps(outputs, ensure_ascii=False),
        "required_outputs_json": json.dumps(required, ensure_ascii=False),
        "missing_required_json": json.dumps(missing, ensure_ascii=False),
        "claims_json": json.dumps(claims, ensure_ascii=False),
        "evidence_ids_json": json.dumps(evidence, ensure_ascii=False),
        "n_calls": len(steps),
        "n_evidence": len(evidence),
    }
'''

CODE_SYNTH_TASK = '''import json


def main(question: str, outputs_json: str, required_outputs_json: str,
         claims_json: str, evidence_ids_json: str) -> dict:
    def clean(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, float):
            return round(value, 6)
        if isinstance(value, list):
            return [clean(item) for item in value]
        if isinstance(value, dict):
            return {key: clean(item) for key, item in value.items()}
        return value

    skip = {
        "v_combined", "s_per_surface", "delta_pressure", "delta_suction",
        "u_nonpathing", "eps", "claims", "evidence_ids", "definition",
        "interpretation", "documents", "source_documents", "level_names",
        "groups",
    }
    outputs = json.loads(outputs_json or "{}")
    required = json.loads(required_outputs_json or "[]")
    computed = {key: clean(value) for key, value in outputs.items()
                if key not in skip}
    task = {
        "kind": "answer",
        "question": question,
        "required_outputs": required,
        "computed": computed,
        "claims": json.loads(claims_json or "[]"),
        "evidence_ids": json.loads(evidence_ids_json or "[]"),
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''

CODE_SYNTH_PARSE = '''import json


def main(text: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    return {
        "answer": d.get("answer", ""),
        "cited": ", ".join(map(str, d.get("cited_outputs", []))),
        "cited_outputs_json": json.dumps(d.get("cited_outputs", []), ensure_ascii=False),
        "missing_json": json.dumps(d.get("missing_outputs", []), ensure_ascii=False),
        "ungrounded_json": json.dumps(d.get("ungrounded_claims", []), ensure_ascii=False),
        "literature_json": json.dumps(d.get("literature_claims", []), ensure_ascii=False),
        "cited_evidence_json": json.dumps(
            d.get("cited_evidence_ids", []), ensure_ascii=False),
    }
'''

CODE_CRITIC_FINDINGS = '''import json
import re


def _as_list(value):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            value = []
    return value if isinstance(value, list) else []


def _as_dict(value):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            value = {}
    return value if isinstance(value, dict) else {}


def main(query: str, steps_json: str, outputs_json: str,
         required_outputs_json: str, missing_required_json: str,
         evidence_ids_json: str, synth_missing_json: str,
         synth_ungrounded_json: str, synth_literature_json: str,
         synth_cited_evidence_json: str, synth_cited_outputs_json: str) -> dict:
    issues = []
    steps = _as_list(steps_json)
    outputs = _as_dict(outputs_json)
    required = [str(key) for key in _as_list(required_outputs_json)]
    if not steps:
        issues.append("tool grounding: AA produced no executable tool steps")
    for step in steps:
        if not isinstance(step, dict):
            continue
        if step.get("ok") is not True:
            issues.append(f"tool grounding: step {step.get('step')} "
                          f"{step.get('tool')} failed: {step.get('error')}")
    missing_required = _as_list(missing_required_json)
    if missing_required:
        issues.append("tool grounding: required outputs missing from execution: "
                      + ", ".join(map(str, missing_required)))
    if not required:
        issues.append("tool grounding: plan did not declare required_outputs")
    metadata_keys = {
        "claims", "evidence_ids", "query", "pair_keys", "parts", "source",
        "target_part", "tilt_convention", "bounded_keys", "ddof", "N",
        "n_parts", "n_pairs",
    }
    required_numeric = [key for key in required if key not in metadata_keys]
    cited_outputs = {str(item) for item in _as_list(synth_cited_outputs_json)}
    if required_numeric:
        missing_cited = [key for key in required_numeric if key not in cited_outputs]
        if missing_cited:
            issues.append("tool grounding: final answer does not cite required outputs: "
                          + ", ".join(missing_cited))
    requested = [f"{a}+{b}" for a, b in
                 re.findall(r"(?<!\\d)(\\d{1,2})\\+(\\d{1,3})(?!\\d)", query or "")]
    used_pairs = {str(key) for key in (outputs.get("pair_keys") or [])}
    if requested and used_pairs:
        missing_pairs = [key for key in requested if key not in used_pairs]
        if missing_pairs:
            issues.append("intent alignment: query asks " + ", ".join(missing_pairs)
                          + " but tools used " + ", ".join(sorted(used_pairs)))
    missing_outputs = _as_list(synth_missing_json)
    if missing_outputs:
        issues.append("tool grounding: missing required outputs: "
                      + ", ".join(map(str, missing_outputs)))
    ungrounded = _as_list(synth_ungrounded_json)
    if ungrounded:
        issues.append("tool grounding: ungrounded claims: "
                      + ", ".join(map(str, ungrounded)))
    literature = _as_list(synth_literature_json)
    cited = [str(item) for item in _as_list(synth_cited_evidence_json)]
    available = {str(item) for item in _as_list(evidence_ids_json)}
    if literature:
        if not cited:
            issues.append(f"evidence grounding: {len(literature)} literature claims "
                          "without a cited evidence id")
        outside = [item for item in cited if item not in available]
        if outside:
            issues.append("evidence grounding: cited ids are not in the retrieved "
                          "context: " + ", ".join(outside[:5]))
    for label, key, bound in (("radius", "Trc_in", 0.005), ("length", "Tlc_in", 0.01)):
        vals = []
        for value in (outputs.get(key) or []):
            try:
                vals.append(abs(float(value)))
            except (TypeError, ValueError):
                pass
        over = [value for value in vals if value > bound]
        if over:
            issues.append(f"safety bounds: {label} offset {max(over):.6f} in exceeds "
                          f"the {bound:.4f} in shop-floor limit")
    bounded = outputs.get("bounded_keys") or []
    if bounded:
        issues.append("safety bounds: offsets were clipped for "
                      + ", ".join(map(str, bounded)))
    for key, limit, label in (("phi_drift", 0.75, "drift"),
                              ("psi_variability", 1.0, "variability")):
        vals = []
        for value in (outputs.get(key) or []):
            try:
                vals.append(abs(float(value)))
            except (TypeError, ValueError):
                pass
        over = [value for value in vals if value > limit]
        if over:
            issues.append(f"validity bounds: {label} proxy exceeds threshold: "
                          f"{max(over):.6f} > {limit}")
    task = {
        "kind": "critique",
        "candidate_degraded": bool(issues),
        "detected_issues": issues,
        "n_revise": 0,
        "critique_budget_L": 4,
    }
    return {
        "task": json.dumps(task, ensure_ascii=False),
        "findings_json": json.dumps(issues, ensure_ascii=False),
    }
'''

CODE_CRITIC_FINDINGS_REVISE = CODE_CRITIC_FINDINGS.replace(
    '"n_revise": 0', '"n_revise": 1'
)

CODE_KGA_FINDINGS = '''import json


def _as_list(value):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            value = []
    return value if isinstance(value, list) else []


def main(evidence_ids_json: str, synth_literature_json: str,
         synth_cited_ids_json: str, synth_missing_json: str,
         synth_ungrounded_json: str) -> dict:
    issues = []
    available = {str(item) for item in _as_list(evidence_ids_json)}
    if not available:
        issues.append("evidence grounding: no knowledge-base chunk was retrieved")
    literature = _as_list(synth_literature_json)
    cited = [str(item) for item in _as_list(synth_cited_ids_json)]
    if literature and not cited:
        issues.append("evidence grounding: literature claims have no cited chunk id")
    outside = [item for item in cited if item not in available]
    if outside:
        issues.append("evidence grounding: cited chunks are not in the retrieved context: "
                      + ", ".join(outside[:5]))
    missing = _as_list(synth_missing_json)
    if missing:
        issues.append("tool grounding: missing required outputs: "
                      + ", ".join(map(str, missing)))
    ungrounded = _as_list(synth_ungrounded_json)
    if ungrounded:
        issues.append("tool grounding: ungrounded claims: "
                      + ", ".join(map(str, ungrounded)))
    task = {
        "kind": "critique",
        "candidate_degraded": bool(issues),
        "detected_issues": issues,
        "n_revise": 0,
        "critique_budget_L": 4,
    }
    return {
        "task": json.dumps(task, ensure_ascii=False),
        "findings_json": json.dumps(issues, ensure_ascii=False),
    }
'''

_CRA_PARSE_HEAD = '''import json


def main(text: str, findings_json: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    try:
        findings = json.loads(findings_json or "[]")
    except Exception:
        findings = []
    decision = d.get("decision", "accept")
    if decision not in ("accept", "revise", "escalate"):
        decision = "accept"
    if findings and decision == "accept":
        decision = "{fallback}"
    budget_used = {base} + (1 if decision == "revise" else 0)
    return {
        "decision": decision,
        "issues_json": json.dumps(d.get("issues", []), ensure_ascii=False),
        "budget_remaining": max(0, 4 - budget_used),
    }
'''

CODE_CRA_PARSE_SAFE = (
    _CRA_PARSE_HEAD.replace("{fallback}", "revise").replace("{base}", "0")
)
CODE_CRA_PARSE_FINAL = (
    _CRA_PARSE_HEAD.replace("{fallback}", "escalate").replace("{base}", "1")
)
CODE_CRA_PARSE_KGA = (
    _CRA_PARSE_HEAD.replace("{fallback}", "escalate").replace("{base}", "0")
)

CODE_CRA_PARSE = '''import json


def main(text: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    return {
        "decision": d.get("decision", "accept"),
        "issues_json": json.dumps(d.get("issues", []), ensure_ascii=False),
        "budget_remaining": d.get("budget_remaining", 4),
    }
'''

CODE_AA2_TASK = '''import json


def _load(text, default):
    try:
        return json.loads(text or "")
    except Exception:
        return default


def main(query: str, instruction: str, pair_keys_json: str,
         plan_json: str, findings_json: str, review_issues_json: str) -> dict:
    task = {
        "kind": "plan",
        "mode": "maka",
        "attempt": 1,
        "question": query,
        "instruction": instruction,
        "selection_hint": {"pair_keys": _load(pair_keys_json, [])},
        "dataset": {"name": "inspection_pairs.csv", "n_parts": 16, "n_pair_keys": 15},
        "repair_of": _load(plan_json, {}),
        "critic_findings": _load(findings_json, []),
        "review_issues": _load(review_issues_json, []),
        "required_outputs_required": True,
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''

CODE_KGA_TASK = '''import json


def main(instruction: str, claims_json: str, evidence_ids_json: str) -> dict:
    task = {
        "kind": "answer",
        "question": instruction,
        "required_outputs": ["claims"],
        "computed": {"claims": json.loads(claims_json)},
        "evidence_ids": json.loads(evidence_ids_json),
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''

CODE_KGA_PARSE = '''import json


def main(text: str) -> dict:
    try:
        d = json.loads(text)
    except Exception:
        d = {}
    if isinstance(d, dict) and d.get("error"):
        raise ValueError(str(d.get("error")))
    return {
        "answer": d.get("answer", ""),
        "literature_json": json.dumps(d.get("literature_claims", []), ensure_ascii=False),
        "cited_ids_json": json.dumps(d.get("cited_evidence_ids", []), ensure_ascii=False),
        "missing_json": json.dumps(d.get("missing_outputs", []), ensure_ascii=False),
        "ungrounded_json": json.dumps(d.get("ungrounded_claims", []), ensure_ascii=False),
    }
'''

CODE_SYNTH_KGA_TASK = '''import json


def main(question: str, claims_json: str, evidence_ids_json: str) -> dict:
    claims = json.loads(claims_json)
    task = {
        "kind": "answer",
        "question": question,
        "required_outputs": ["claims"],
        "computed": {"claims": claims},
        "claims": claims,
        "evidence_ids": json.loads(evidence_ids_json),
    }
    return {"task": json.dumps(task, ensure_ascii=False)}
'''


def v(name: str, sel: list) -> dict:
    return {"variable": name, "value_selector": sel}


def out(typ: str) -> dict:
    return {"type": typ}


# ---------------------------------------------------------------- the graph
def build_graph() -> dict:
    nodes: list[dict] = []
    edges: list[dict] = []

    # ---- row 0: entry + CA routing
    nodes.append(start_node(0, 0))
    nodes.append(code_node("code_pairs", 300, 0, "解析引用 · 配对键 i+j（前置处理）",
                           CODE_PAIRS, [v("query", ["sys", "query"])],
                           {"pair_keys": out("array[string]"),
                            "pair_keys_json": out("string")},
                           "从用户查询中提取配对键（如 2+17）；没有提到时留空，由 AA 决定范围，绝不静默使用 2+17。"))
    nodes.append(code_node("code_smalltalk", 600, 200, "识别问候/致谢等小对话",
                           CODE_SMALLTALK, [v("query", ["sys", "query"])],
                           {"is_smalltalk": out("string")},
                           "只有纯问候/致谢才算小对话；带计算或文献问题的长句继续走多智能体。"))
    nodes.append(if_else_node("if_smalltalk", 900, 200, "是否小对话？",
                              ["code_smalltalk", "is_smalltalk"], "=", "yes",
                              "yes → 直接回复；否则进入 CA 路由。"))
    nodes.append(answer_node("answer_smalltalk", 1200, 200,
                             "直接回复 · 小对话（不进入检索与评审）",
                             "你好！我是 MAKA 决策支持智能体。\n\n"
                             "我可以基于知识图谱与工具库回答 Ti-6Al-4V 加工偏差、让刀补偿、"
                             "刀具磨损与切削温度等问题。\n\n"
                             "示例：\n"
                             "- `pair 2+17 的 average 与 std deviation 是多少？`\n"
                             "- `Ti-6Al-4V 干切削时切削温度升高的机制是什么？请引用文献依据`"))
    nodes.append(code_node("code_ca_task", 600, 0, "组装 CA 路由任务规格",
                           CODE_CA_TASK, [v("query", ["sys", "query"])],
                           {"task": out("string")}))
    nodes.append(llm_node("ca_llm", 900, 0,
                          "CA 中央智能体 · 路由决策（步骤 2，方程 1）",
                          SYSTEM_CA,
                          "用户查询：{{#sys.query#}}\n\n"
                          "状态（已装载资源）：数据集 inspection_pairs.csv"
                          "（16 个零件、15 个配对键），知识图谱（2701 条三元组），"
                          f"Dify 知识库《{DATASET_NAME}》（4 篇文献、370 个分块）\n\n"
                          "路由策略（方程 1）：归一化指令 + 选择下游智能体 + 有效性判定条件\n\n"
                          "<task_json>{{#code_ca_task.task#}}</task_json>\n\n"
                          "输出要求：只输出一个 JSON 对象，形如 "
                          '{"agent_id": "analysis", "instruction": "<归一化指令>", '
                          '"tool_categories": ["statistics_indexing"]}。'
                          "instruction 必须保留用户查询的全部约束（如引用文献）。",
                          "把查询归一化为指令，选择 AA 或 KGA，输出 JSON 路由决策。"))
    nodes.append(code_node("code_ca_parse", 1200, 0, "解析路由决策",
                           CODE_CA_PARSE, [v("text", ["ca_llm", "text"])],
                           {"agent_id": out("string"), "instruction": out("string"),
                            "categories": out("string")}))
    nodes.append(if_else_node("if_route", 1500, 0, "路由分支：AA / KGA",
                              ["code_ca_parse", "agent_id"], "=", "analysis",
                              "agent_id=analysis 走 AA 工具链；否则走 KGA 检索路径。"))

    # ---- AA lane (if_route TRUE)
    nodes.append(code_node("code_aa_task", 1800, -80, "组装 AA 工具序列任务规格",
                           CODE_AA_TASK,
                           [v("query", ["sys", "query"]),
                            v("instruction", ["code_ca_parse", "instruction"]),
                            v("pair_keys_json", ["code_pairs", "pair_keys_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("aa_llm", 2100, -80,
                          "AA 分析智能体 · 选择工具调用序列（步骤 3）",
                          SYSTEM_AA,
                          "用户查询：{{#sys.query#}}\n\n"
                          "归一化指令：{{#code_ca_parse.instruction#}}\n\n"
                          + CATALOGUE + "\n<task_json>{{#code_aa_task.task#}}</task_json>\n\n"
                          "输出要求：只输出一个 JSON 对象，形如 "
                          '{"calls": [["rb_compute_average", {"pair_keys": ["2+17"]}]], '
                          '"required_outputs": ["mean_per_pair_in"]}。'
                          "选择最少但充分的工具，按依赖顺序排列；"
                          '依赖前一步输出的参数写成 {"$from": <步骤号>, "key": "<输出键>"}。'
                          "缺少用户指定的 pair_keys 时不要猜测 2+17；未指定配对时由你决定"
                          "（通常是省略 pair_keys 使用全部配对）。"
                          "required_outputs 只填本次答案必须引用的输出键。",
                          "选择并执行工具调用序列，得到每步工具输出。"))
    nodes.append(code_node("code_aa_parse", 2400, -80, "解析工具调用序列",
                           CODE_AA_PARSE, [v("text", ["aa_llm", "text"])],
                           {"calls_text": out("string"), "calls_json": out("string"),
                            "plan_json": out("string"),
                            "required_outputs_json": out("string"),
                            "n_calls": out("number")}))
    nodes.append(mcp_tool_node("tool_execute_plan", 2700, -80,
                               "AA 计划执行器 · MCP 动态工具调用",
                               "execute_plan",
                               {"plan": _tool_param(["code_aa_parse", "plan_json"])},
                               "按 AA 生成的 calls 顺序动态执行 MCP 工具，解析 $from 绑定，"
                               "返回每一步工具、参数、输出与缺失的 required_outputs。"))
    nodes.append(code_node("code_plan_result", 3000, -80, "解析计划执行结果",
                           CODE_PLAN_RESULT, [v("body", ["tool_execute_plan", "json"])],
                           {"steps_json": out("string"), "steps_text": out("string"),
                            "outputs_json": out("string"),
                            "required_outputs_json": out("string"),
                            "missing_required_json": out("string"),
                            "claims_json": out("string"),
                            "evidence_ids_json": out("string"),
                            "n_calls": out("number"), "n_evidence": out("number")}))

    nodes.append(code_node("code_synth_task", 4200, -80, "组装候选答案任务规格",
                           CODE_SYNTH_TASK,
                           [v("question", ["sys", "query"]),
                            v("outputs_json", ["code_plan_result", "outputs_json"]),
                            v("required_outputs_json",
                              ["code_plan_result", "required_outputs_json"]),
                            v("claims_json", ["code_plan_result", "claims_json"]),
                            v("evidence_ids_json", ["code_plan_result", "evidence_ids_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("synth_llm", 4500, -80,
                          "CA 中央智能体 · 整合综合候选答案（步骤 5/6）",
                          SYSTEM_SYNTH,
                          "用户查询：{{#sys.query#}}\n\n"
                          "动态工具执行输出与证据化上下文：\n"
                          "<task_json>{{#code_synth_task.task#}}</task_json>\n\n"
                          "只输出 JSON：{answer, cited_outputs, missing_outputs, "
                          "ungrounded_claims, literature_claims, cited_evidence_ids}；"
                          "cited_outputs 只填 task_json 里 computed 的实际键名"
                          "，必须覆盖 task_json.required_outputs 中列出的数值输出；"
                          "不要填论文符号。",
                          "综合真实工具输出（步骤 5），输出候选答案（步骤 6）。"))
    nodes.append(code_node("code_synth_parse", 4800, -80, "解析候选答案",
                           CODE_SYNTH_PARSE, [v("text", ["synth_llm", "text"])],
                           {"answer": out("string"), "cited": out("string"),
                            "cited_outputs_json": out("string"),
                            "missing_json": out("string"),
                            "ungrounded_json": out("string"),
                            "literature_json": out("string"),
                            "cited_evidence_json": out("string")}))

    nodes.append(code_node("code_critic_findings", 4200, 140, "确定性四类检查（规则级）",
                           CODE_CRITIC_FINDINGS,
                           [v("query", ["sys", "query"]),
                            v("steps_json", ["code_plan_result", "steps_json"]),
                            v("outputs_json", ["code_plan_result", "outputs_json"]),
                            v("required_outputs_json",
                              ["code_plan_result", "required_outputs_json"]),
                            v("missing_required_json",
                              ["code_plan_result", "missing_required_json"]),
                            v("evidence_ids_json",
                              ["code_plan_result", "evidence_ids_json"]),
                            v("synth_missing_json", ["code_synth_parse", "missing_json"]),
                            v("synth_ungrounded_json", ["code_synth_parse", "ungrounded_json"]),
                            v("synth_literature_json", ["code_synth_parse", "literature_json"]),
                            v("synth_cited_evidence_json",
                              ["code_synth_parse", "cited_evidence_json"]),
                            v("synth_cited_outputs_json",
                              ["code_synth_parse", "cited_outputs_json"])],
                           {"task": out("string"), "findings_json": out("string")},
                           "论文 §3.4 的四类确定性检查：意图对齐、工具接地完整性、"
                           "证据接地、安全与有效性边界；发现非空时 CRA 不能接受。"))
    nodes.append(llm_node("cra_llm", 5100, -80,
                          "CRA 评审智能体 · 评审决策（步骤 7，方程 2）",
                          SYSTEM_CRA,
                          "用户查询：{{#sys.query#}}\n\n"
                          "候选答案：\n{{#code_synth_parse.answer#}}\n\n"
                          "候选结构化字段：cited_outputs={{#code_synth_parse.cited#}}; "
                          "missing_outputs={{#code_synth_parse.missing_json#}}; "
                          "ungrounded_claims={{#code_synth_parse.ungrounded_json#}}; "
                          "cited_evidence_ids={{#code_synth_parse.cited_evidence_json#}}\n\n"
                          "实际执行工具与步骤：{{#code_plan_result.steps_text#}}\n"
                          "必需输出：{{#code_plan_result.required_outputs_json#}}\n\n"
                          "规则级检查发现：\n{{#code_critic_findings.findings_json#}}\n\n"
                          "<task_json>{{#code_critic_findings.task#}}</task_json>",
                          "评审候选答案，输出决策 accept / revise / escalate。"))
    nodes.append(code_node("code_cra_parse", 5400, -80, "解析评审决策",
                           CODE_CRA_PARSE_SAFE,
                           [v("text", ["cra_llm", "text"]),
                            v("findings_json", ["code_critic_findings", "findings_json"])],
                           {"decision": out("string"), "issues_json": out("string"),
                            "budget_remaining": out("number")}))
    nodes.append(if_else_node("if_cra", 5700, -80, "评审决策：accept？",
                              ["code_cra_parse", "decision"], "=", "accept",
                              "accept → 最终答案；否则进入 revise / escalate 判定。"))

    nodes.append(answer_node("answer_accept", 6000, -180, "直接回复 · 最终答案（accept，步骤 8）",
                             "{{#code_synth_parse.answer#}}\n\n---\n"
                             "**MAKA 审计链** · decision=accept · 修改预算 L=4 剩余 "
                             "{{#code_cra_parse.budget_remaining#}}\n"
                             "- 路由：`{{#code_ca_parse.agent_id#}}` · 指令："
                             "{{#code_ca_parse.instruction#}}\n"
                             "- AA 计划工具序列：{{#code_aa_parse.calls_text#}}\n"
                             "- 实际 MCP 执行：{{#code_plan_result.steps_text#}}\n"
                             "- 必需输出：{{#code_plan_result.required_outputs_json#}}\n"
                             "- 证据：KG 检索 {{#code_plan_result.n_evidence#}} 条候选；"
                             "正文引用 {{#code_synth_parse.cited_evidence_json#}}\n"
                             "- 引用输出：{{#code_synth_parse.cited#}}\n"
                             "- 评审：{{#code_cra_parse.decision#}}"))

    nodes.append(if_else_node("if_revise", 6000, 20, "revise 还是 escalate？",
                              ["code_cra_parse", "decision"], "=", "revise",
                              "revise → 带评审意见回到 AA 修复（步骤 7→2 回路）；"
                              "否则预算耗尽 → 转人工（human-in-the-loop）。"))

    # ---- revise lane (if_cra FALSE -> if_revise TRUE): step 7 loops back to step 2
    nodes.append(code_node("code_aa2_task", 6300, 20, "组装修复任务规格（repair）",
                           CODE_AA2_TASK,
                           [v("query", ["sys", "query"]),
                            v("instruction", ["code_ca_parse", "instruction"]),
                            v("pair_keys_json", ["code_pairs", "pair_keys_json"]),
                            v("plan_json", ["code_aa_parse", "plan_json"]),
                            v("findings_json", ["code_critic_findings", "findings_json"]),
                            v("review_issues_json", ["code_cra_parse", "issues_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("aa2_llm", 6600, 20,
                          "AA 分析智能体 · 修复被驳回的调用序列（步骤 7→2 回路）",
                          SYSTEM_AA,
                          "修复任务：CRA 驳回了上一轮计划，根据其意见重新生成完整工具计划。\n\n"
                          "上一轮计划：{{#code_aa_parse.plan_json#}}\n"
                          "CRA 意见：{{#code_cra_parse.issues_json#}}\n"
                          "规则检查发现：{{#code_critic_findings.findings_json#}}\n\n"
                          + CATALOGUE + "\n"
                          "<task_json>{{#code_aa2_task.task#}}</task_json>\n\n"
                          "输出要求：只输出一个 JSON 对象，形如 "
                          '{"calls": [["<工具标识符>", {"pair_keys": [...]}]], '
                          '"required_outputs": ["..."]}；'
                          "按依赖顺序修复缺失/错误步骤，参数可用 $from 绑定前一步输出。",
                          "第 7 步把修订后的指令送回第 2 步，AA 修复被标记的调用。"))
    nodes.append(code_node("code_aa2_parse", 6900, 20, "解析修复后的序列",
                           CODE_AA_PARSE, [v("text", ["aa2_llm", "text"])],
                           {"calls_text": out("string"), "calls_json": out("string"),
                            "plan_json": out("string"),
                            "required_outputs_json": out("string"),
                            "n_calls": out("number")}))
    nodes.append(mcp_tool_node("tool_execute_plan2", 7200, 20,
                               "AA 修复计划执行器 · MCP 动态工具调用",
                               "execute_plan",
                               {"plan": _tool_param(["code_aa2_parse", "plan_json"])},
                               "重新执行修复后的 AA 计划，返回每一步工具与输出。"))
    nodes.append(code_node("code_plan_result2", 7500, 20, "解析修复计划执行结果",
                           CODE_PLAN_RESULT, [v("body", ["tool_execute_plan2", "json"])],
                           {"steps_json": out("string"), "steps_text": out("string"),
                            "outputs_json": out("string"),
                            "required_outputs_json": out("string"),
                            "missing_required_json": out("string"),
                            "claims_json": out("string"),
                            "evidence_ids_json": out("string"),
                            "n_calls": out("number"), "n_evidence": out("number")}))

    # revise lane: deterministic safety check on new comp results
    nodes.append(code_node("code_critic2_findings", 8400, 160,
                           "确定性四类检查（规则级 · 复审）",
                           CODE_CRITIC_FINDINGS_REVISE,
                           [v("query", ["sys", "query"]),
                            v("steps_json", ["code_plan_result2", "steps_json"]),
                            v("outputs_json", ["code_plan_result2", "outputs_json"]),
                            v("required_outputs_json",
                              ["code_plan_result2", "required_outputs_json"]),
                            v("missing_required_json",
                              ["code_plan_result2", "missing_required_json"]),
                            v("evidence_ids_json",
                              ["code_plan_result2", "evidence_ids_json"]),
                            v("synth_missing_json", ["code_synth2_parse", "missing_json"]),
                            v("synth_ungrounded_json", ["code_synth2_parse", "ungrounded_json"]),
                            v("synth_literature_json", ["code_synth2_parse", "literature_json"]),
                            v("synth_cited_evidence_json",
                              ["code_synth2_parse", "cited_evidence_json"]),
                            v("synth_cited_outputs_json",
                              ["code_synth2_parse", "cited_outputs_json"])],
                           {"task": out("string"), "findings_json": out("string")},
                           "对修复轮工具输出执行与第一轮相同的四类确定性检查。"))

    nodes.append(code_node("code_synth2_task", 8700, 20, "组装候选答案任务规格（复审）",
                           CODE_SYNTH_TASK,
                           [v("question", ["sys", "query"]),
                            v("outputs_json", ["code_plan_result2", "outputs_json"]),
                            v("required_outputs_json",
                              ["code_plan_result2", "required_outputs_json"]),
                            v("claims_json", ["code_plan_result2", "claims_json"]),
                            v("evidence_ids_json",
                              ["code_plan_result2", "evidence_ids_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("synth2_llm", 9000, 20,
                          "CA 中央智能体 · 重新综合候选答案",
                          SYSTEM_SYNTH,
                          "用户查询：{{#sys.query#}}\n\n"
                          "修复后工具输出（修复轮真实 MCP 调用结果）：\n"
                          "<task_json>{{#code_synth2_task.task#}}</task_json>\n\n只输出 JSON。"))
    nodes.append(code_node("code_synth2_parse", 9300, 20, "解析候选答案",
                           CODE_SYNTH_PARSE, [v("text", ["synth2_llm", "text"])],
                           {"answer": out("string"), "cited": out("string"),
                            "cited_outputs_json": out("string"),
                            "missing_json": out("string"),
                            "ungrounded_json": out("string"),
                            "literature_json": out("string"),
                            "cited_evidence_json": out("string")}))
    nodes.append(llm_node("cra2_llm", 9600, 20,
                          "CRA 评审智能体 · 复审（步骤 7）",
                          SYSTEM_CRA,
                          "用户查询：{{#sys.query#}}\n\n"
                          "修复后的候选答案：\n{{#code_synth2_parse.answer#}}\n\n"
                          "候选结构化字段：cited_outputs={{#code_synth2_parse.cited#}}; "
                          "missing_outputs={{#code_synth2_parse.missing_json#}}; "
                          "ungrounded_claims={{#code_synth2_parse.ungrounded_json#}}; "
                          "cited_evidence_ids={{#code_synth2_parse.cited_evidence_json#}}\n\n"
                          "实际执行工具与步骤：{{#code_plan_result2.steps_text#}}\n"
                          "必需输出：{{#code_plan_result2.required_outputs_json#}}\n\n"
                          "修复轮规则级检查发现：\n{{#code_critic2_findings.findings_json#}}\n\n"
                          "<task_json>{{#code_critic2_findings.task#}}</task_json>\n"))
    nodes.append(code_node("code_cra2_parse", 9900, 20, "解析复审决策",
                           CODE_CRA_PARSE_FINAL,
                           [v("text", ["cra2_llm", "text"]),
                            v("findings_json", ["code_critic2_findings", "findings_json"])],
                           {"decision": out("string"), "issues_json": out("string"),
                            "budget_remaining": out("number")}))
    nodes.append(if_else_node("if_cra2", 10200, 20, "复审决策：accept？",
                              ["code_cra2_parse", "decision"], "=", "accept",
                              "复审通过 → 最终答案；否则 → 转人工复核。"))
    nodes.append(answer_node("answer2_accept", 10500, -80, "直接回复 · 修复后最终答案（accept）",
                             "{{#code_synth2_parse.answer#}}\n\n---\n"
                             "**MAKA 审计链** · decision=accept · 经 1 轮 revise 修复\n"
                             "- 路由：`{{#code_ca_parse.agent_id#}}`\n"
                             "- AA 修复计划序列：{{#code_aa2_parse.calls_text#}}\n"
                             "- 实际 MCP 执行：{{#code_plan_result2.steps_text#}}\n"
                             "- 必需输出：{{#code_plan_result2.required_outputs_json#}}\n"
                             "- 证据：KG 检索 {{#code_plan_result2.n_evidence#}} 条候选；"
                             "正文引用 {{#code_synth2_parse.cited_evidence_json#}}\n"
                             "- 复审：{{#code_cra2_parse.decision#}}"))
    nodes.append(answer_node("answer2_escalate", 10500, 120, "直接回复 · 转人工复核（escalate）",
                             "**已升级（escalate）**：复审仍未通过，转人工复核"
                             "（论文 §3.4 的人机交接路径）。\n\n"
                             "复审意见：{{#code_cra2_parse.issues_json#}}"))
    nodes.append(answer_node("answer_escalate", 6300, 160, "直接回复 · 预算耗尽转人工（escalate）",
                             "**已升级（escalate）**：CRA 评审未通过且修改预算 L 已耗尽，"
                             "转人工复核（human-in-the-loop）。\n\n"
                             "评审意见：{{#code_cra_parse.issues_json#}}"))

    # ---- KGA lane (if_route FALSE)
    nodes.append(knowledge_retrieval_node(
        "kb_retrieve", 1800, 340,
        "KGA 知识图谱智能体 · 检索知识库（步骤 3 · Dify 知识库）",
        ["sys", "query"], [DATASET_ID], KB_TOP_K,
        f"检索《{DATASET_NAME}》：4 篇文献、重叠滑动窗口分块（≤1000 字符、500 重叠）、"
        "256-d 词法嵌入，top_k=24（论文 top_k0）；证据引用由后续 code_kb_claims "
        "与 CRA 检查。"))
    nodes.append(code_node("code_kb_claims", 2100, 340, "整理知识库分块证据",
                           CODE_KB_CLAIMS, [v("body", ["kb_retrieve", "result"])],
                           {"claims_json": out("string"), "claims_lines": out("string"),
                            "evidence_ids_json": out("string"),
                            "n_evidence": out("number")}))
    nodes.append(code_node("code_kga_task", 2400, 340, "组装 KGA 声明任务规格",
                           CODE_KGA_TASK,
                           [v("instruction", ["code_ca_parse", "instruction"]),
                            v("claims_json", ["code_kb_claims", "claims_json"]),
                            v("evidence_ids_json", ["code_kb_claims", "evidence_ids_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("kga_llm", 2700, 340,
                          "KGA 知识图谱智能体 · 证据化上下文（步骤 4）",
                          SYSTEM_KGA,
                          "归一化指令：{{#code_ca_parse.instruction#}}\n\n"
                          f"检索来源：Dify 知识库《{DATASET_NAME}》"
                          "（4 篇文献、370 个分块，论文 §4.3 重叠滑动窗口复现）\n\n"
                          "检索结果：\n{{#code_kb_claims.claims_lines#}}\n\n"
                          "<task_json>{{#code_kga_task.task#}}</task_json>\n\n"
                          "输出要求：只输出一个 JSON 对象，形如 "
                          '{"answer": "<回答>", "literature_claims": ["<表述>"], '
                          '"cited_evidence_ids": ["<分块编号>"]}；'
                          "每个 cited_evidence_ids 都必须来自检索结果的 #chunk 编号。",
                          "从知识库分块中给出证据化上下文，每条表述引用分块编号。"))
    nodes.append(code_node("code_kga_parse", 3000, 340, "解析声明",
                           CODE_KGA_PARSE, [v("text", ["kga_llm", "text"])],
                           {"answer": out("string"), "literature_json": out("string"),
                            "cited_ids_json": out("string"),
                            "missing_json": out("string"),
                            "ungrounded_json": out("string")}))
    nodes.append(code_node("code_synth_kga_task", 3300, 340, "组装候选答案任务规格",
                           CODE_SYNTH_KGA_TASK,
                           [v("question", ["sys", "query"]),
                            v("claims_json", ["code_kb_claims", "claims_json"]),
                            v("evidence_ids_json", ["code_kb_claims", "evidence_ids_json"])],
                           {"task": out("string")}))
    nodes.append(llm_node("synth_kga_llm", 3600, 340,
                          "CA 中央智能体 · 整合综合（步骤 5/6）",
                          SYSTEM_SYNTH,
                          "用户查询：{{#sys.query#}}\n\n"
                          "KGA 提供的证据化上下文：\n"
                          "{{#code_kb_claims.claims_lines#}}\n\n"
                          "<task_json>{{#code_synth_kga_task.task#}}</task_json>\n\n只输出 JSON。"))
    nodes.append(code_node("code_synth_kga_parse", 3900, 340, "解析候选答案",
                           CODE_KGA_PARSE, [v("text", ["synth_kga_llm", "text"])],
                           {"answer": out("string"), "literature_json": out("string"),
                            "cited_ids_json": out("string"),
                            "missing_json": out("string"),
                            "ungrounded_json": out("string")}))
    nodes.append(code_node("code_critic_kga_findings", 4050, 540,
                           "KGA 证据检查（规则级）",
                           CODE_KGA_FINDINGS,
                           [v("evidence_ids_json", ["code_kb_claims", "evidence_ids_json"]),
                            v("synth_literature_json",
                              ["code_synth_kga_parse", "literature_json"]),
                            v("synth_cited_ids_json",
                              ["code_synth_kga_parse", "cited_ids_json"]),
                            v("synth_missing_json",
                              ["code_synth_kga_parse", "missing_json"]),
                            v("synth_ungrounded_json",
                              ["code_synth_kga_parse", "ungrounded_json"])],
                           {"task": out("string"), "findings_json": out("string")},
                           "检查知识库是否真正检索到证据、最终答案是否引用检索分块；"
                           "没有证据时 CRA 不得接受。"))
    nodes.append(llm_node("cra_kga_llm", 4200, 340,
                          "CRA 评审智能体 · 评审（步骤 7）",
                          SYSTEM_CRA,
                          "用户查询：{{#sys.query#}}\n\n"
                          "候选答案：\n{{#code_synth_kga_parse.answer#}}\n\n"
                          "候选结构化字段：literature_claims="
                          "{{#code_synth_kga_parse.literature_json#}}; cited_evidence_ids="
                          "{{#code_synth_kga_parse.cited_ids_json#}}; missing_outputs="
                          "{{#code_synth_kga_parse.missing_json#}}; ungrounded_claims="
                          "{{#code_synth_kga_parse.ungrounded_json#}}\n\n"
                          "规则级检查发现：\n"
                          "{{#code_critic_kga_findings.findings_json#}}\n\n"
                          "<task_json>{{#code_critic_kga_findings.task#}}</task_json>\n"))
    nodes.append(code_node("code_cra_kga_parse", 4500, 340, "解析评审决策",
                           CODE_CRA_PARSE_KGA,
                           [v("text", ["cra_kga_llm", "text"]),
                            v("findings_json",
                              ["code_critic_kga_findings", "findings_json"])],
                           {"decision": out("string"), "issues_json": out("string"),
                            "budget_remaining": out("number")}))
    nodes.append(if_else_node("if_cra_kga", 4800, 340, "评审决策：accept？",
                              ["code_cra_kga_parse", "decision"], "=", "accept",
                              "accept → 最终答案；否则 → 转人工复核。"))
    nodes.append(answer_node("answer_kga_accept", 5100, 240, "直接回复 · 最终答案（accept）",
                             "{{#code_synth_kga_parse.answer#}}\n\n---\n"
                             "**MAKA 审计链（KGA 路径）** · decision=accept\n"
                             "- 路由：`knowledge_graph` · 检索：{{#sys.query#}}"
                             " → {{#code_kb_claims.n_evidence#}} 条知识库分块\n"
                             "- 引用分块编号：{{#code_synth_kga_parse.cited_ids_json#}}\n"
                             "- 评审：{{#code_cra_kga_parse.decision#}}"))
    nodes.append(answer_node("answer_kga_escalate", 5100, 440, "直接回复 · 转人工复核（escalate）",
                             "**已升级（escalate）**：转人工复核（human-in-the-loop）。\n\n"
                             "评审意见：{{#code_cra_kga_parse.issues_json#}}"))

    # ---- edges
    def edge(src: str, dst: str, handle: str = "source",
             src_type: str | None = None, dst_type: str | None = None) -> dict:
        tmap = {n["id"]: n["data"]["type"] for n in nodes}
        return {
            "id": f"{src}-{dst}",
            "source": src,
            "target": dst,
            "sourceHandle": handle,
            "targetHandle": "target",
            "type": "custom",
            "zIndex": 0,
            "selected": False,
            "data": {
                "sourceType": src_type or tmap[src],
                "targetType": dst_type or tmap[dst],
                "isInIteration": False,
                "isInLoop": False,
            },
        }

    edges += [
        edge("start", "code_pairs"),
        edge("code_pairs", "code_smalltalk"),
        edge("code_smalltalk", "if_smalltalk"),
        edge("if_smalltalk", "answer_smalltalk", "true"),
        edge("if_smalltalk", "code_ca_task", "false"),
        edge("code_ca_task", "ca_llm"),
        edge("ca_llm", "code_ca_parse"),
        edge("code_ca_parse", "if_route"),
        # AA lane
        edge("if_route", "code_aa_task", "true"),
        edge("code_aa_task", "aa_llm"),
        edge("aa_llm", "code_aa_parse"),
        edge("code_aa_parse", "tool_execute_plan"),
        edge("tool_execute_plan", "code_plan_result"),
        edge("code_plan_result", "code_synth_task"),
        edge("code_plan_result", "code_critic_findings"),
        edge("code_synth_task", "synth_llm"),
        edge("synth_llm", "code_synth_parse"),
        edge("code_synth_parse", "cra_llm"),
        edge("code_synth_parse", "code_critic_findings"),
        edge("code_critic_findings", "cra_llm"),
        edge("cra_llm", "code_cra_parse"),
        edge("code_cra_parse", "if_cra"),
        edge("if_cra", "answer_accept", "true"),
        edge("if_cra", "if_revise", "false"),
        # revise lane
        edge("if_revise", "code_aa2_task", "true"),
        edge("code_aa2_task", "aa2_llm"),
        edge("aa2_llm", "code_aa2_parse"),
        edge("code_aa2_parse", "tool_execute_plan2"),
        edge("tool_execute_plan2", "code_plan_result2"),
        edge("code_plan_result2", "code_synth2_task"),
        edge("code_plan_result2", "code_critic2_findings"),
        edge("code_synth2_task", "synth2_llm"),
        edge("synth2_llm", "code_synth2_parse"),
        edge("code_critic2_findings", "cra2_llm"),
        edge("code_synth2_parse", "cra2_llm"),
        edge("code_synth2_parse", "code_critic2_findings"),
        edge("cra2_llm", "code_cra2_parse"),
        edge("code_cra2_parse", "if_cra2"),
        edge("if_cra2", "answer2_accept", "true"),
        edge("if_cra2", "answer2_escalate", "false"),
        edge("if_revise", "answer_escalate", "false"),
        # KGA lane
        edge("if_route", "kb_retrieve", "false"),
        edge("kb_retrieve", "code_kb_claims"),
        edge("code_kb_claims", "code_kga_task"),
        edge("code_kga_task", "kga_llm"),
        edge("kga_llm", "code_kga_parse"),
        edge("code_kga_parse", "code_synth_kga_task"),
        edge("code_synth_kga_task", "synth_kga_llm"),
        edge("synth_kga_llm", "code_synth_kga_parse"),
        edge("code_synth_kga_parse", "cra_kga_llm"),
        edge("code_synth_kga_parse", "code_critic_kga_findings"),
        edge("code_critic_kga_findings", "cra_kga_llm"),
        edge("cra_kga_llm", "code_cra_kga_parse"),
        edge("code_cra_kga_parse", "if_cra_kga"),
        edge("if_cra_kga", "answer_kga_accept", "true"),
        edge("if_cra_kga", "answer_kga_escalate", "false"),
    ]

    return {
        "nodes": nodes,
        "edges": edges,
        "viewport": {"x": 0, "y": 0, "zoom": 0.5},
    }


def main() -> None:
    if not MCP_SERVER_IDENTIFIER:
        raise SystemExit(
            "MAKA_MCP_SERVER_IDENTIFIER is not set.  Register the bridge in the Dify "
            f"console (Tools -> MCP, server URL {BRIDGE}/mcp, header "
            f"Authorization: Bearer {API_KEY}), then pass the provider's "
            "server_identifier from the tool_mcp_providers table:\n"
            "  MAKA_MCP_SERVER_IDENTIFIER=<id> python build_canvas.py")
    graph = build_graph()
    OUT.write_text(json.dumps(graph, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT}  nodes={len(graph['nodes'])} edges={len(graph['edges'])}")


if __name__ == "__main__":
    main()
