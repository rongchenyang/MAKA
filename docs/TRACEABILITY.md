# 公式级追溯（论文 → 代码）

`configs/default.yaml` 的每一处 ASSUMPTION 注释都指向本文件。规则：

- **VERBATIM** = 论文原文给了数值或公式，代码照抄；
- **DERIVED** = 论文没直接给数，但可由其公式/表格推出，推导写在代码注释里；
- **ASSUMPTION** = 论文未披露，本复现自行设定，并在此登记取值与理由。

代码位置一律给"文件 + 符号名"，不给行号（行号会腐烂）。

---

## §3.1 中央代理与路由

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| 式 (1) `(a_t, q̃_t, s_t⁺) = π_C(q_t, s_t)` | `orchestration.py:Orchestrator.ask` 的第 (1)(2) 步；`agents/central.py:CentralAgent.route` | VERBATIM |
| `s_t` 的先验状态（已加载资源参与路由） | `orchestration.py` 在循环前 `state.load(ResourceRef(...))`，`State.summary()` 进路由提示词 | DERIVED：论文写"路由在预处理后的状态上评估"，未说资源清单怎么进提示词 |
| `u_C` 预处理：把查询引用的附件挂进状态 | `agents/central.py:CentralAgent.preprocess` + `_extract_references` | DERIVED |
| 回退启发式 `π_D`（关键词 + 可用资源） | `schema.py:deterministic_route`、`_ANALYSIS_KEYWORDS`、`_KG_KEYWORDS` | DERIVED：§3.1 只说"falls back to a deterministic heuristic π_D"，关键词表是本复现构造的 |
| 路由输出契约与语义校验 | `schema.py:ROUTER_SCHEMA`、`validate_router_output` | DERIVED |
| 每条查询的路由错误率 5% | `llm/simulated.py:_task_route` + `model_profiles.yaml:routing_error` | **ASSUMPTION = 0.05**（论文未报路由准确率） |

## §3.2 分析代理与工具链

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| `τ_{1:K} = ((j_1,x_1),…,(j_K,x_K))` | `planning.py:Plan`（`calls: list[ToolCall]`） | VERBATIM |
| `z_k = T_{j_k}(x_k)` | `tools/registry.py:ToolRegistry.execute` | VERBATIM |
| 参数绑定到前序步输出 | `planning.py:resolve_args`（`{"$from": k, "key": …}`） | DERIVED：论文提到中间结果传递，具体绑定语法自定 |
| 出处映射 `output_ref` | `provenance.py:ProvenanceMap`、`registry.make_output_ref`（`"<tool>#<step>:<摘要>"`） | DERIVED |
| 表 2 的 7 类 17 工具 | `constants.py:TOOL_CATEGORIES` + `tools/*.py:register`；缺一个就 `RuntimeError` | VERBATIM |
| 仅基础设施的调用不计入选择得分 | `constants.py:INFRA_TOOLS` | DERIVED：§4.4.2 排除 infrastructure-only helper calls |

## §3.3 知识图谱代理与检索

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| `G_t = (V_t, E_t, R_t)` | `kg/graph.py:KnowledgeGraph` | VERBATIM |
| `c_t = R_K(q̃_t, G_t)` | `kg/graph.py:KnowledgeGraph.retrieve`，经 `tools/kg_tools.py` 的 `kg_retrieve` 暴露 | VERBATIM |
| 预过滤 `p = min(N, max(m, ⌈αN⌉))` | `graph.py:retrieve` 内 `p = min(N, max(min_retained, ceil(alpha*N)))` | VERBATIM（公式），**α=0.05、m=32 为 ASSUMPTION** |
| 阈值 `τ = μ + 2σ` | 同上，`sigma_multiplier=2.0` | VERBATIM |
| 无通过项时回退 top-`k_0` | `RetrievalResult.used_fallback_top_k0` | VERBATIM（**k_0=24 为 ASSUMPTION**） |
| 受限深度/广度邻域扩展 + 已访问集 | `graph.py:retrieve` 的 expansion 段（`depth_M=2`、`breadth_M=8`，**ASSUMPTION**） | DERIVED |
| `score = v·q + λ·u·q` | `graph.py:retrieve`（`lambda_context=0.35`，**ASSUMPTION**） | DERIVED |
| 表 3 的四篇文献规模 | `constants.py:KG_SOURCE_DOCUMENTS`，`kg/build.py:build_and_save` 逼近目标三元组/实体/关系数 | VERBATIM |
| 1000 字符窗口、500 重叠 | `kg/chunker.py` + `default.yaml:kg_construction` | VERBATIM |
| 抽取器 `gpt-oss-120b` | `default.yaml:kg_construction.extractor_model` | VERBATIM |
| 嵌入后端 | `kg/embeddings.py:get_embedder`（`lexical` 默认 / `openai_embeddings`） | DERIVED：论文未给嵌入模型 |

## §3.4 评审代理

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| 式 (2) `(d_t, a_{t+1}, q̃_{t+1}, s_t⁺) = π_R(q_t, y_t, s_t)` | `agents/critic.py:CriticAgent.review` | VERBATIM |
| `d_t ∈ {accept, revise, escalate}` | `constants.py:DECISION_*`；非法值一律降级为 escalate/accept | VERBATIM |
| 检查一：意图一致性 | `CriticAgent._check_intent`（查询里的 `i+(i+15)` 对被计划覆盖） | DERIVED |
| 检查二：工具接地完整性 | `_check_tool_grounding`（`ungrounded_claims` / `missing_outputs`） | DERIVED |
| 检查三：证据接地 | `_check_evidence_grounding`（引用 id 必须 ∈ `c_t`） | DERIVED |
| 检查四：安全 / 有效性边界 | `_check_safety` | **边界值全是 ASSUMPTION**：`max_radius_offset_in=0.005`、`max_length_offset_in=0.01`（取表 4 最大打印值的 ~3 倍）、`max_drift_fraction=0.75`、`max_variability_proxy=1.0` |
| 评审预算 `L = 4` | `default.yaml:critic.critique_budget_L` | **ASSUMPTION**：论文只说"bounded by a critique budget" |
| `n_revise ≥ L` 时强制 escalate | `critic.py:review` + `tests/test_critic.py` | VERBATIM（语义），阈值随 L 假设 |
| 脏候选检出率 0.93 / 误报率 0.04 / 修复成功率 0.82 | `llm/simulated.py:_task_critique` + `model_profiles.yaml` | **ASSUMPTION**（论文只给结果 F1，不给检测率） |

## §3.5 物理接地的偏差分解

`tools/decomposition.py:decompose` 是纯分子实现，全部 VERBATIM：

| 论文符号 | 代码键 |
| --- | --- |
| `v = δ^p + δ^s`，`s = v/2` | `s` |
| `p_k = v_k/2` | `p`（入参） |
| `u = s − p` | `u` |
| `u = c_k + b_k(n−1) + ε` | `c_baseline`、`b_drift`、`eps` |
| `ñ = (N+1)/2` | `n_tilde` |
| `b_k = Σ(n−ñ)(u−ū) / Σ(n−ñ)²` | `b` |
| `w^d = b_k(ñ−1)` | `w_drift` |
| `c_k = ū − b_k(ñ−1)` | `c_baseline` |
| `w^ε = √(Σε²/(N−2))`，`N ≥ 3` | `w_eps`；`MIN_PARTS_FOR_DISPERSION = 3` |
| `ŝ(n*) = p + c + b(n*−1)` | `tools/decomposition.py:rb_compute_attribution_fractions`（`s_hat`） |
| `φ^p, φ^c, φ^d` | `phi_pathing` / `phi_compliance` / `phi_drift`：`a_k = |p_k| + |c_k| + |b_k(ñ−1)| + ε`，`φ^{p,c,d} = {·}/a_k`，故 `Σφ = 1` 由构造保证（**ε=1e-9 ASSUMPTION**，见 `default.yaml:attribution.epsilon`） |
| `ψ^w` | `psi_variability = w^ε / (|ŝ(n*)| + ε)` |
| θ = 25° | `constants.py:TOOL_TILT_DEG` |

**倾角投影的矛盾**：正文写 `t_r = Δcosθ, t_l = Δsinθ`（比值 `tan25° = 0.4663`），而表 4 每一行 `Tlc/Trc = 2.1445 = cot25°`。两种约定都实现且可切换（`tools/compensation.py:CONVENTION_PAPER_TEXT` / `CONVENTION_TABLE_4`，工具参数 `tilt_convention`），默认取 §3.5 正文的 `paper_text`，因此 `table_4_compensation.csv` 的比值列是 0.466 而非论文的 2.145。`tests/test_tools.py` 同时锁住两种约定，推导记录在 `data/paper_reference.py:TILT_RATIO_COT25`。

## §4.2 数字孪生与 RMVM

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| RMVM 路径误差场 | `physics/virtual_machine.py:pathing_field` | DERIVED |
| 让刀/挠曲代理 | `physics/deflection.py:DeflectionSurrogate`、`fit_to_reference` | DERIVED（** Surrogate 系数由图 7 反标定 **） |
| 15 个测量对与跨向位置 `span=(pos+1)/15` | `physics/geometry.py:PAIRS` | DERIVED（论文给 `i+(i+15)` 约定） |
| 六个计算位置 → 测量对映射 | `geometry.py:FORCE_CALCULATION_LOCATIONS`（Pt.4→`2+17`、Pt.5→`3+18`、Pt.6→`4+19`） | VERBATIM（按第 16 页图 7a 的带坐标提取核对） |

## §4.4 基准

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| §4.4.1 L1/L2/L3，各 25 问共 75 | `benchmark/questions.py:tool_use_questions`、`benchmark/tool_use.py` | VERBATIM |
| 每层最少调用数 1/2/3 | `constants.py:LEVEL_MIN_CALLS` | DERIVED |
| §4.4.2 6 模型 × 75 = 450 成对试验，drop 0.3 | `benchmark/critic_ablation.py`、`scoring.degradation` | VERBATIM；**"drop 与 corrupt 各按 0.3 独立施加"是 DERIVED 读法**，只有它能让论文自报的 423/450 = 94% 退化试验数可达 |
| §4.4.3 KG vs no-KG，75 问 + MCQ | `benchmark/kg_eval.py` | VERBATIM；**`kg_prior_hit=0.35` 为 ASSUMPTION，且不随模型规模变化**，这是 KG 增益复现值均匀偏高的根因 |
| 机制模型 `P(L) = r_step^n_L · o_chain^(n_L−1)` | `benchmark/calibration.py` | DERIVED：只用 L1/L2 闭式标定，L3 作为样本外预测，残差进 `results/calibration.csv` |
| 论文报告值 | `configs/model_profiles.yaml` 的 `reported:` 段、`constants.py:PaperNumbers`、`data/paper_reference.py` | VERBATIM，**仅用于画对比与算 delta，不参与任何复现指标计算** |

## §5 案例研究

| 论文 | 代码 | 口径 |
| --- | --- | --- |
| 表 4 刀具补偿 | `benchmark/case_study.py` → `results/case_study/table_4_compensation.csv` | VERBATIM 对照 |
| 表 5 两面位移读数 | `table_5_simulation.csv` + `data/paper_reference.py:FIGURE_7_DISPLACEMENT` | VERBATIM（pdfplumber 定位提取） |
| 表 6 刀 wear 包络 / 表 7 挠曲 | `table_6_wear_envelope.csv`、`table_7_deflection.csv` | DERIVED |
| 图 8 四级回路 | `figure_8_stages.csv`、`figures.py:fig8_staged` | VERBATIM 对照 |
| 回路 4.3 s/问 | `default.yaml:digital_twin.loop_runtime_reported_s` | VERBATIM；确定性轨不产真实延迟，需 Track A 对照 |

## 已记录的与论文的差异

1. **表 5 顶面"最小位移"读数不是图 7b 的 argmin**：论文写 0.00089（左起第 5 张），图 7b 顶面标签的真实最小值是 0.00053（Pt.2）；底面一致（0.00010，Pt.2）。四组常量：`TABLE_5_LOWEST` / `TABLE_5_LOWEST_AT` / `TABLE_5_LOWEST_ACTUAL` / `TABLE_5_LOWEST_ACTUAL_AT`，图 7 图面直接标注。
2. **§3.5 倾角投影与表 4 差一个余切**（见上）。
3. **L3 通过率系统性高估**（复现 86% vs 论文 35.3%）：`$from` 绑定让依赖顺序在结构上不可能出错，机制模型未建模这一点。
4. **KG 增益过于均匀**（各模型 +0.31~+0.35 vs 论文 +0.005~+0.242）：单一 `kg_prior_hit` 未按模型规模区分。
5. **合成数据的叶尖幅值触发安全裁剪**：`table_4_compensation.csv` 中 `12+27`~`16+31` 五对的 `Trc_in` 被钉在 `critic.safety.max_radius_offset_in = 0.005`，比值列随之从 0.466 漂到 0.49~0.73；论文的表 4 全部在该上界之内。`agents/critic.py:_check_safety` 的 `bounded_keys` 分支就是为这种情况准备的。
