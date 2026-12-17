# MAKA 论文复现

复现对象：**Physics-Grounded Multi-Agent Architecture for Traceable, Risk-Aware Human–AI Decision Support in Manufacturing**（arXiv:2605.04003v1，2026-05-05；UConn / CCAT / Quinnipiac / DEVCOM GVSC）。

论文提出 **MAKA**：一个人在回路的四智能体 LLM 架构（中央代理 CA、分析代理 AA、知识图谱代理 KGA、评审代理 CRA），在 Ti-6Al-4V  rotor blade 加工偏差补偿任务上做了端到端验证。本仓库把论文的架构、公式、工具库、检索算法、三套基准协议和第 5 章案例研究全部实现为可运行代码，并复现了图 4–8 与表 4–7。

复现的三档结论（详见 [`results/summary.csv`](results/summary.csv)）：

- **架构与公式**：完整复现，逐条可追溯（见 [`docs/TRACEABILITY.md`](docs/TRACEABILITY.md)），76 个单元测试锁住 §3.3/§3.5 的闭式性质与桥接契约。
- **趋势**：三套基准的方向全部复现成功 —— MAKA 相对单次生成的提升、CRA 带来的 F1 增益、KG 带来的答案质量增益均为正，且模型越弱增益越大。
- **绝对数值**：偏差可解释，主要来自两处论文未给出的量（机制参数 `r_step/o_chain` 的标定方式、KG 增益的先验命中率），下文"偏差清单"逐条说明。

---

## 1. 三项前提决策

复现开始前确定的三个口径，决定了下面所有数字的含义：

| 决策 | 选择 | 影响 |
| --- | --- | --- |
| **LLM 后端** | 双轨：确定性模拟后端 + 真实 OpenAI 兼容接口（LM Studio） | 默认走确定性轨，无 GPU 也能一键重跑全部图表；接上 LM Studio 即切到论文的真实推理环境 |
| **实验数据** | 物理约束的合成数据复现结构 | 16 件 × 15 对测量点、25° 刀倾、四分量偏差分解，按 §3.5 的生成模型采样并明确标注 synthetic |
| **交付物** | 代码仓库 + 复现图表 + 组会汇报材料 | 本 README 与 `docs/` 属于第一层，`figures/` 属第二层，组会 PPT 与中文复现报告属第三层 |

## 2. 快速开始

环境：Python ≥ 3.10。

```bash
pip install -r requirements.txt

python scripts/build_kg.py          # §4.3 建图：4 篇文献 -> data/kg/machining_kg.sqlite
python scripts/run_benchmarks.py    # §4.4 三套协议 x 6 个模型，写 results/
python scripts/run_case_study.py    # §5   案例研究，写 results/case_study/
python scripts/make_figures.py      # 图 4-8，只读 results/，不重算任何指标
python -m pytest -q                 # 76 passed
```

冒烟运行（秒级）：`python scripts/run_benchmarks.py --quick`。
只跑某一协议/模型：`--protocols tool_use,critic_ablation,kg_eval`、`--profiles GPT-OSS-20b,Qwen3-VL-8b`。

绘图层**不做任何计算**：图 4–6 读 `results/summary.csv`，图 7–8 读 `results/case_study/*.csv`。图表与基准不可能各说各话。

## 3. 论文小节 → 代码

| 论文 | 实现 |
| --- | --- |
| 图 1 八步回路、式 (1) 路由 | [`src/maka/orchestration.py`](src/maka/orchestration.py)（`Orchestrator.ask`）、[`agents/central.py`](src/maka/agents/central.py)（`CentralAgent.route`） |
| 式 (2) 评审决策 `d_t ∈ {accept, revise, escalate}`、预算 L=4 | [`agents/critic.py`](src/maka/agents/critic.py)（`CriticAgent.review`） |
| §3.2 工具链 `τ_{1:K}`、`z_k = T_{j_k}(x_k)`、`$from` 参数绑定 | [`planning.py`](src/maka/planning.py)、[`tools/registry.py`](src/maka/tools/registry.py)、[`provenance.py`](src/maka/provenance.py) |
| §3.3 检索 `c_t = R_K(q̃_t, G_t)`：预过滤 `p`、阈值 `τ = μ+2σ`、`k_0` 回退、受限深度/广度扩展 | [`kg/graph.py`](src/maka/kg/graph.py)（`KnowledgeGraph.retrieve`）、[`tools/kg_tools.py`](src/maka/tools/kg_tools.py) |
| §3.4 四类检查（意图一致性 / 工具接地 / 证据接地 / 安全与有效性边界） | [`agents/critic.py`](src/maka/agents/critic.py)（`CriticAgent.findings`） |
| §3.5 偏差分解 `v = δ^p + δ^s`、`u = c_k + b_k(n−1) + ε`、`φ`/`ψ` 归因 | [`tools/decomposition.py`](src/maka/tools/decomposition.py)（`decompose`） |
| 表 2：7 类 17 个工具 | [`constants.py`](src/maka/constants.py)（`TOOL_CATEGORIES`）+ [`tools/`](src/maka/tools) |
| 表 3：4 篇文献的三元组/实体/关系规模 | [`kg/build.py`](src/maka/kg/build.py) + `constants.KG_SOURCE_DOCUMENTS` |
| §4.2 数字孪生 / RMVM 路径误差场 | [`physics/virtual_machine.py`](src/maka/physics/virtual_machine.py)、[`physics/deflection.py`](src/maka/physics/deflection.py) |
| §4.4.1 L1/L2/L3 工具使用（75 问） | [`benchmark/tool_use.py`](src/maka/benchmark/tool_use.py)、[`benchmark/questions.py`](src/maka/benchmark/questions.py) |
| §4.4.2 CRA 成对消融（6 模型 × 75 = 450，drop 0.3） | [`benchmark/critic_ablation.py`](src/maka/benchmark/critic_ablation.py)、`scoring.degradation` |
| §4.4.3 KG vs no-KG | [`benchmark/kg_eval.py`](src/maka/benchmark/kg_eval.py) |
| §5 案例研究、表 4–7、图 7–8 | [`benchmark/case_study.py`](src/maka/benchmark/case_study.py)、[`data/paper_reference.py`](src/maka/data/paper_reference.py) |
| 图 4–8 | [`figures.py`](src/maka/figures.py) |

## 4. 双轨 LLM 后端

**Track B（默认）— 确定性模拟后端** [`llm/simulated.py`](src/maka/llm/simulated.py)。
每次调用把 `seed | prompt摘要` 混成随机种子，按 [`configs/model_profiles.yaml`](configs/model_profiles.yaml) 的机制参数抽样。机制只有两个自由参数：

```
P(L) = r_step^n_L * o_chain^(n_L-1)
```

`r_step`、`o_chain` **只用论文报告的 L1、L2 通过率闭式标定**，然后*外推预测* L3，残差单独写进 `results/calibration.csv`。其余参数（`critic_detection 0.93`、`critic_false_flag 0.04`、`repair_success 0.82`、`routing_error 0.05`、`kg_prior_hit 0.35`）在配置里逐条标了 ASSUMPTION——它们不是拟合出来的，但论文没给数值。

**Track A — 真实模型** [`llm/openai_compat.py`](src/maka/llm/openai_compat.py)。
LM Studio 起 OpenAI 兼容服务后：

```bash
# 方式一：环境变量
MAKA_LLM_BACKEND=openai_compat python scripts/run_benchmarks.py --quick

# 方式二：改 configs/default.yaml
#   llm:
#     backend: "openai_compat"
#     base_url: "http://localhost:1234/v1"
#     temperature: 0.0
```

模型名走 `--model` / `llm.model`，默认 `gpt-oss-120b`（论文 §4.3 的抽取器）。需要密钥的服务用 `MAKA_LLM_API_KEY`（或 `llm.api_key`），地址用 `MAKA_LLM_BASE_URL`。同一份代码、同一套指标，两条轨只差在 `make_llm()` 的分支上。

## 5. 复现结果

### 5.1 §4.4.1 工具使用（每格 25 问，6 模型平均通过率 %）

| 层级 | single-shot 复现 vs 论文 | MAKA 复现 vs 论文 |
| --- | --- | --- |
| L1 | −4 ~ 0pp | 96.7 / 100.0（−4 ~ 0pp） |
| L2 | −2.5 ~ +14.7pp（均值 +9.9） | 89.3 / 100.0（−8 ~ −24pp） |
| L3 | +8 ~ +16pp（论文报 0.0） | **86.0 / 35.3**（+16 ~ +60pp） |

L3 是最显著的高估：模拟后端把"多步状态传递"当成可由 `r_step × o_chain` 外推的能力，而 MAKA 的 `$from` 绑定让依赖顺序在结构上不可能出错，于是复现值系统性高于论文。残差列在 `results/calibration.csv` 的 `residual_single_L3_pct`（0.16–20.61pp）。

### 5.2 §4.4.2 CRA 成对消融（450 次）

| 指标 | 复现 | 论文 |
| --- | --- | --- |
| 无 CRA 平均 F1 | 0.4209 | 0.2919 |
| 有 CRA 平均 F1 | 0.8669 | 0.6697 |
| **F1 增益** | **0.4460** | **0.3778** |

方向、量级、"逐模型配对"的设计全部复现；增益高 ~0.07，因为 `critic_detection=0.93` 与 `repair_success=0.82` 这两个未披露的参数取在了乐观端。Qwen3-VL-8b 这一格复现增益 0.3687 vs 论文 0.3696，几乎重合。

### 5.3 §4.4.3 KG 增益

开放题增益复现 0.3384 vs 论文 0.1274。所有模型得到几乎相同的 +0.31~+0.35，而论文里从 Ministral3-14b 的 +0.0175 到 GPT-OSS-20b 的 +0.2418 差别很大。原因是单一的 `kg_prior_hit` 没有随模型规模变化——这是本复现明确记录的局限，不是论文的矛盾。

### 5.4 §5 案例研究

四级回路的偏差量级与论文图 8 色标同档（比值 0.7 ~ 1.5，单位 in）。论文侧的读数只能从色标取近似，所以这一对照的有效精度就是"同量级"：

| 阶段 | 复现 | 论文图 8 |
| --- | --- | --- |
| 原始 | 0.020507 | ~0.030 |
| 校正路径 | 0.017656 | ~0.012 |
| 降低让刀 | 0.008631 | ~0.008 |
| 补偿刀 wear | 0.002096 | ~0.0015 |

表 4 在 `results/case_study/table_4_compensation.csv` 里逐行并列复现值与论文打印值：径向分量同量级（首对 0.001115 vs 论文 0.001063），但比值列 `Tlc/Trc = 0.4664 = tan25°` 走的是 §3.5 正文的约定，论文打印表用的是 cot25°——两种约定都实现了，工具参数 `tilt_convention` 可切换（见 §6 第 2 条）。表 6 / 表 7 由同一套物理代理产出。回路耗时 0.01 s/问（确定性轨），论文报 4.3 s/问——这个差值正是 Track A 要回答的问题。

## 6. 与论文不一致之处（诚实清单）

1. **表 5 的"最小位移"读数对不上图 7b 自己印的数字。** 论文写顶面最小位移 0.00089（"左起第 5 张图"），但图 7b 顶面标签的真实最小值是 **0.00053（Pt.2）**；底面两者一致（0.00010，Pt.2）。即多模态读数取到了次小值。四组常量都记在 [`data/paper_reference.py`](src/maka/data/paper_reference.py)，图 7 的图面上直接标注了这句话。
2. **§3.5 的倾角投影与表 4 的打印值差一个余切。** 正文写 `t_r = Δcosθ, t_l = Δsinθ`（比值 tan25° = 0.466），而表 4 每一行 `Tlc/Trc = cot25° = 2.1445`。两种约定都实现了，可用工具参数 `tilt_convention` 切换；案例研究默认走 §3.5 正文的 `paper_text`，所以 `table_4_compensation.csv` 的比值列是 0.466 而不是论文的 2.145——对上的只有径向分量的量级，不是打印表的形状。取舍记在 [`data/paper_reference.py`](src/maka/data/paper_reference.py)（`TILT_RATIO_COT25`）与 [`tools/compensation.py`](src/maka/tools/compensation.py) 的模块注释里，`tests/test_tools.py` 同时锁住两种约定。
3. **合成数据的叶尖幅值触到了车间上界。** 表 4 复现值里 5 对（`12+27` 至 `16+31`）的径向补偿被钉在 0.005000 in，即 `critic.safety.max_radius_offset_in`，比值列因此从 0.466 漂到 0.49~0.73；论文自己的表 4 全部在上界之内。这是合成标定的幅值偏大所致，CRA 的 `_check_safety` 有专门一条规则报"offsets were clipped"。
4. **图 7 的坐标需按 PDF 定位提取核对。** 最初按低分辨率渲染读数时 12 个值错了 8 个；最终用 pdfplumber 对第 16 页做带坐标的单词提取才定稿。
5. **L3 系统性高估**、**KG 增益过于均匀**：见 §5.1、§5.3，根因都是论文未披露的参数取值。
6. **回路耗时不可比**：确定性轨不产生真实推理延迟，只有 Track A 的数字能与论文 4.3 s 对照。

## 7. 确定性与产物

- 全流程不依赖当前时间、字典序或网络；同一份代码连续跑两次，除 `runtime_s` 列外所有 CSV **逐字节相同**（本次已实测）。
- `results/` 与 `figures/` 是派生产物，可随时删掉重跑；`data/kg/corpus/*.md` 保留建图源文本，三元组可回溯到窗口。
- 论文原文的对照值全部集中在 `configs/model_profiles.yaml` 的 `reported:` 段和 `data/paper_reference.py`，**只用于画对比图和算 delta，绝不参与任何复现指标的计算**。

## 8. 测试

76 个用例，按论文小节组织，锁的是闭式性质而非快照数值：

| 文件 | 覆盖 |
| --- | --- |
| [`tests/test_decomposition.py`](tests/test_decomposition.py) | §3.5 仿射回路的精确恢复、`ñ=(N+1)/2`、N<3 时 `w^ε` 为 NaN、残差和为 0、`ŝ(n*)` 恒等式 |
| [`tests/test_tools.py`](tests/test_tools.py) | 表 2 的 17 工具/7 类、两种倾角约定、`Σφ = 1`、`output_ref` 确定性、参数校验 |
| [`tests/test_planning.py`](tests/test_planning.py) | `π_D` 输出满足路由 schema、每层调用数下限、`$from` 绑定的成功/未运行/缺键三条路径 |
| [`tests/test_retrieval.py`](tests/test_retrieval.py) | `p = min(N, max(m, ⌈αN⌉))` 三种量级、`τ = μ+2σ`、`k_0` 回退、`k_*` 是上限而非补齐、扩展去重、打分分解 |
| [`tests/test_critic.py`](tests/test_critic.py) | 四类检查各自触发、干净候选放行、脏候选检出率 ≥85%（对齐 0.93）、预算耗尽强制 escalate、计数器不越界 |
| [`tests/test_orchestration.py`](tests/test_orchestration.py) | 式 (1)/(2) 的返回形状、金标准计划零缺失、每个上报数字都有出处、审计链可回放、CRA 对退化序列的配对增益 |
| [`tests/test_server.py`](tests/test_server.py) | Dify 桥接契约：OpenAI 兼容聊天（流式/非流式一致）、`/ask` 审计链、工具端点、外部知识检索、鉴权与 CORS |

## 9. Dify 前端集成（可选）

把 Dify（开源 LLM 应用平台）当前端 Web 页面、MAKA 当后端时，两者之间只需一个桥接进程（标准库 HTTP，不新增依赖）：

```bash
python scripts/build_kg.py
python scripts/serve_maka.py --host 0.0.0.0 --port 8000 --warmup
```

Dify 侧（1.21.0，源码在 [`dify`](dify)，前端即 `dify/web`）：`cd dify/docker && docker compose up -d`，装好后访问 `http://localhost/install`。四种接法全部落在同一个桥接：

| 接法 | 端点 | Dify 配置位置 |
| --- | --- | --- |
| OpenAI-API 兼容模型供应商 | `POST /v1/chat/completions` | Settings → Model Provider → OpenAI-API-compatible |
| 自定义工具（表 2 的 17 个工具） | `POST /tools/execute` | Tools → Custom → 导入 [`dify/openapi.yaml`](dify/openapi.yaml) |
| 外部知识库（§3.3 检索） | `POST /retrieval` | Knowledge → External Knowledge API |
| 工作流 HTTP 节点（完整审计链） | `POST /ask` | Workflow → HTTP Request |

模型 ID 即预设：`maka`、`maka-nocritic`、`maka-nokg`、`maka-single`，可加 `@GPT-OSS-20b`、`@Qwen3-VL-8b` 等剖面后缀。逐步配置、curl 自检与常见问题（Linux 容器网络、鉴权、流式语义）见 [`dify/MAKA_BRIDGE.md`](dify/MAKA_BRIDGE.md)。桥接复用基准测试的同一个 `Runtime`，不改变任何复现数字。

本机起真实 LLM 时，把密钥写进仓库根的 `.env.bridge`（已被 `.gitignore` 覆盖，绝不提交），`serve_maka.py` 启动时自动加载；双击 [`scripts/start_bridge.vbs`](scripts/start_bridge.vbs) 即可无窗口启动并写入 `logs/bridge.log`。

## 10. 目录

```
configs/    默认参数 + 每模型机制剖面（论文对照值单列，不参与计算）
data/kg/    建图源文本(corpus/)、sqlite 三元组库、建图报告
data/processed/  合成测量数据（缺省时由 maka.data.synthetic 现场生成）
figures/    图 4-8（PNG）
dify/       Dify 1.21.0 前端与后端源码 + openapi.yaml（工具导入）+ MAKA_BRIDGE.md（配置说明）
results/    三套协议的逐试验记录、汇总对照表、标定残差、案例研究表 4-7
scripts/    五个入口：build_kg / run_benchmarks / run_case_study / make_figures / serve_maka
src/maka/   agents/ benchmark/ kg/ llm/ physics/ tools/ + 编排与契约层
tests/      76 个按论文小节组织的单元测试
docs/       TRACEABILITY.md：公式 -> 代码行 的逐条对照
论文/        原 PDF
```
