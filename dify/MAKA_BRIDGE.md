# Dify × MAKA 集成

Dify 负责前端（聊天页、多用户、应用编排），MAKA 负责后端（论文的四代理回路、表 2 工具库、§3.3 知识图谱检索）。两者之间只隔一层 HTTP 桥接，桥接进程用仓库自带的 `scripts/serve_maka.py` 启动，**不引入任何新依赖**——传输层是标准库，回路仍是基准测试用的同一个 `Runtime`，复现出的任何数字都不受影响。

```
浏览器
  │  http://localhost/          Dify Web（聊天 / 工作流 / 知识库）
  ▼
Dify（docker compose：web / api / worker / plugin_daemon / db / redis …）
  │
  ├─ 模型供应商（OpenAI-API 兼容）  POST /v1/chat/completions   ← 聊天页、Agent 直接可用
  ├─ 自定义工具（导入 openapi.yaml）POST /tools/execute          ← 表 2 的 17 个工具
  ├─ 外部知识库                    POST /retrieval              ← §3.3 检索 c_t = R_K(q, G_t)
  └─ 工作流 HTTP 节点              POST /ask                    ← 完整 LoopResult + 审计链
  ▼
MAKA 桥接（scripts/serve_maka.py，仅标准库 HTTP）
  └─ Runtime.ask → CA → AA/KGA → CRA
       └─ LLM 后端：确定性模拟（默认）｜openai_compat（LM Studio 真实推理）
```

本目录内容：

| 文件 | 用途 |
| --- | --- |
| `openapi.yaml` | Dify「自定义工具」导入文件（由 `serve_maka.py --write-openapi` 生成，serve 时也可直接拉 `GET /openapi.json`） |
| `MAKA_BRIDGE.md` | 本文件 |

---

## 第 0 步：启动 MAKA 桥接

（以下命令均在 MAKA 仓库根目录执行，即 `dify/` 的上一级。）

```bash
pip install -r requirements.txt          # 一次性
python scripts/build_kg.py               # 首次建图：/retrieval 与 maka/maka-nocritic 预设要用
python scripts/serve_maka.py --host 0.0.0.0 --port 8000 --warmup
```

启动横幅会打印 Dify 侧要填的地址。常用参数：

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--host` / `--port` | `0.0.0.0` / `8000` | Docker 容器要能访问，所以默认不只监听 127.0.0.1 |
| `--profile` | 配置默认 | 模拟后端的模型剖面：`GPT-OSS-20b`、`Qwen3-VL-8b`、`Qwen3-VL-30b`、`Qwen3-VL-4b`、`Ministral3-14b`、`Granite-4H-Tiny` |
| `--backend` | `simulated` | 改成 `openai_compat` 即接 LM Studio（配 `--model`、`llm.base_url`） |
| `--api-key` | 空 | 设了就用 Bearer 鉴权（`/health`、`/openapi.json` 豁免）；对应环境变量 `MAKA_API_KEY` |
| `--public-base-url` | `http://host.docker.internal:8000` | 写进 `openapi.json` 的 servers[0].url，Dify 从容器内访问桥接的真实地址 |
| `--no-trace` | 关 | 聊天回答末尾不追加「MAKA 审计链」尾注；`/ask` 的结构化 trace 不受影响 |
| `--warmup` | 关 | 服务前预建默认 Runtime（建图 + embedding），第一个请求不再等 |
| `--write-openapi PATH` | — | 只生成 OpenAPI YAML 后退出 |

自检（宿主机上）：

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/v1/models
```

## 第 1 步：部署 Dify

Dify 1.21.0 已放在本项目内：前端源码在 [`web`](web)（Next.js），Dify 自己的 API / worker / 插件守护进程也在同一目录，`docker` 是容器编排入口。启动：

```bash
cd dify/docker
cp .env.example .env          # 已存在则跳过
docker compose up -d          # 新版 compose 自带 plugin_daemon 等容器
```

浏览器打开 `http://localhost/install`，创建管理员账号。之后所有配置都在 Dify 界面里完成。

（若该目录被清理，重新克隆到同一位置即可：`git clone --depth 1 https://github.com/langgenius/dify.git dify`。）

> **容器怎么找到 MAKA？** Docker Desktop（Windows / macOS）上 `host.docker.internal` 即宿主机，直接可用。Linux 上该域名默认不存在，见文末「常见问题」第 1 条。

## 第 2 步：接成「OpenAI-API 兼容」模型供应商（聊天页立即可用）

Dify 中：**Settings → Model Provider → OpenAI-API-compatible**（未安装时先安装该插件）→ **Add Model**：

| 字段 | 填写 |
| --- | --- |
| Model Type | LLM |
| Model Name | `maka@GPT-OSS-20b`（推荐；也可只写 `maka` 用默认剖面） |
| API Key | 桥接启动时的 `--api-key`；没设就随便填一个非空值 |
| API endpoint URL | `http://host.docker.internal:8000/v1` |
| Model context length | `8192` |
| Maximum output tokens | `2048` |
| Function calling | **不支持**（Not supported） |
| Streaming | **支持**（开启） |

保存后去 **Studio → 创建空白应用 → 聊天助手**，模型选刚添加的 `maka@GPT-OSS-20b`，即可开聊。回答正文是 MAKA 回路产出的技术回答，末尾附一段中文审计链（decision、轮数、耗时、F1、路由、工具链、证据数、评审轨迹），可随时用 `--no-trace` 关掉。

模型 ID 速查（`模型名@剖面` 的 `@` 后缀可省略，省略则用桥接启动时的 `--profile`）：

| 模型 ID | 回路 | 对应论文 |
| --- | --- | --- |
| `maka` | 完整四代理 + 知识图谱 | §3 完整架构 |
| `maka-nocritic` | 关闭评审代理 CRA | §4.4.2 without-critic 对照 |
| `maka-nokg` | 不挂知识图谱 | §4.4.3 no-KG 对照 |
| `maka-single` | 单次生成 single-shot | §4.4.1 单次调用对照 |

## 第 3 步：接「自定义工具」（17 个表 2 工具）

**Tools → Custom → Create Custom Tool**，二选一：

- **Import from URL**：`http://host.docker.internal:8000/openapi.json`（Dify 服务端会去拉取，地址必须是容器内可达的）；
- **上传本目录的 `openapi.yaml`**（若你的 Dify 不在 Docker 里，先把 YAML 里 `servers[0].url` 改成实际地址，或重新生成：
  `python scripts/serve_maka.py --write-openapi integrations/dify/openapi.yaml --public-base-url http://你的地址:8000`）。

鉴权选 **API Key → Bearer**，值与模型供应商的 API Key 相同。导入后可用的工具以 OpenAPI 文档的 enum 为准：17 个（`maka-nokg` 预设下注册表少 2 个知识图谱工具，为 15 个）。

工具调用的请求/响应形状（与 `tests/test_server.py` 一致）：

```bash
curl -X POST http://127.0.0.1:8000/tools/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "rb_compute_values", "args": {"aggregate": "mean", "axis": 1},
       "model": "maka"}'
# -> {"tool": "...", "ok": true, "output_ref": "...", "values": {...},
#     "table": {"columns": [...], "rows": [[...]], "n_rows": 1, "truncated": false}}
```

连不上或工具名写错时：未知工具返回 404（`tool 'xxx' is not in the loaded library T`），参数错误返回 `200 + ok:false + error`（Dify 的 LLM 节点由此能读到失败原因并重试）。

## 第 4 步：接「外部知识库」（§3.3 检索）

MAKA 的 `/retrieval` 实现了 Dify External Knowledge API 的请求/响应契约：

```
请求  {knowledge_id, query, retrieval_setting: {top_k, score_threshold}}
响应  {records: [{content, score, title, metadata: {document, figure_reference, hop}}]}
```

Dify 中：

1. **Knowledge → External Knowledge API → Create**：API Endpoint 填 `http://host.docker.internal:8000`（Dify 会自动拼 `/retrieval`），API Key 同上；
2. **Knowledge → Create Knowledge → Connect to External Knowledge Base**，选刚建的 API，`knowledge_id` 填 `maka-kg`（桥接忽略该字段，填什么都能通，但 Dify 侧必填）；
3. 召回条数与阈值就是 Dify 检索设置里的 Top K / Score 阈值，原样透传给 §3.3 的检索算法（`p = min(N, max(m, ⌈αN⌉))`、`τ = μ+2σ`、`k_0` 回退全部生效）。

图数据库当前规模：2701 条三元组、3401 个实体、1151 种关系（`python scripts/build_kg.py` 的报告为准）。

## 第 5 步：工作流里用 `/ask`（结构化结果）

在 Dify 工作流里放一个 **HTTP Request** 节点：

- Method `POST`，URL `http://host.docker.internal:8000/ask`
- Headers：`Authorization: Bearer <api-key>`、`Content-Type: application/json`
- Body：`{"query": "{{#sys.query#}}", "model": "maka@GPT-OSS-20b", "include_trace": true}`

响应 JSON 的关键字段：

| 字段 | 含义 |
| --- | --- |
| `answer` | 回路最终答案（纯文本） |
| `answer_markdown` | 答案 + 审计链尾注 |
| `decision` / `turns` / `f1` / `escalated` | 式 (2) 的评审结论与回路统计 |
| `trace` | 逐步审计链 `[{turn, actor, event, ...}]`，可回放 |
| `preset` / `profile` | 本次实际解析出的预设与模型剖面 |
| `route` / `analysis` / `evidence` / `review` | 路由、工具执行、KG 证据、CRA 评审明细 |

## 端点速查与自检

| 端点 | 用途 |
| --- | --- |
| `GET /health` | 存活检查（无需鉴权） |
| `GET /v1/models` | OpenAI 风格模型列表 |
| `POST /v1/chat/completions` | Dify 模型供应商（`stream` 支持） |
| `POST /ask` | 单次查询：`LoopResult` + 审计链 |
| `GET /tools` | 当前注册表的工具目录 |
| `POST /tools/execute` | 执行一个表 2 工具 |
| `POST /retrieval` | Dify 外部知识库 |
| `GET /openapi.json` | 自定义工具导入文档（无需鉴权） |
| `GET /docs` | 浏览器可读的一页速查 |

最小自检脚本：

```bash
# 1. 聊天（非流式）
curl -s http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"maka@GPT-OSS-20b","messages":[{"role":"user","content":"pair 2+17 的平均每面偏差是多少？"}]}'

# 2. 流式（应看到 data: {...} 分块，最后 data: [DONE]）
curl -N http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"maka","stream":true,"messages":[{"role":"user","content":"dry machining 有什么影响？"}]}'

# 3. 工具
curl -s http://127.0.0.1:8000/tools/execute \
  -H "Content-Type: application/json" -d '{"tool":"decompose","args":{}}'

# 4. 检索
curl -s http://127.0.0.1:8000/retrieval \
  -H "Content-Type: application/json" \
  -d '{"knowledge_id":"maka-kg","query":"tool wear surface roughness",
       "retrieval_setting":{"top_k":3,"score_threshold":0}}'
```

## 常见问题

1. **Linux 上 Dify 容器访问不到 `host.docker.internal`。** 在 `docker/docker-compose.yaml` 给会发起请求的容器补一条 `extra_hosts`（Dify 新版的模型插件跑在 `plugin_daemon` 容器里，`api`、`worker` 也要加）：

   ```yaml
   services:
     api:
       extra_hosts: ["host.docker.internal:host-gateway"]
     worker:
       extra_hosts: ["host.docker.internal:host-gateway"]
     plugin_daemon:
       extra_hosts: ["host.docker.internal:host-gateway"]
   ```

   （编辑 `dify/docker/docker-compose.yaml`。）或者干脆把桥接地址写成宿主机的局域网 IP（`--public-base-url http://192.168.x.x:8000` 并重新生成 YAML）。

2. **401 / missing or invalid bearer token。** 三处 key 必须一致：桥接的 `--api-key`、模型供应商的 API Key、自定义工具/外部知识库的 API Key。

3. **聊天一直转圈或超时。** 先确认容器内可达：

   ```bash
   docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://host.docker.internal:8000/health').read())"
   ```

4. **流式为什么不是逐 token 出来？** MAKA 回路是同步的，`stream=true` 是**传输级流式**：答案一次算完后再分块下发（40 字符一块，最后 `data: [DONE]`）。对 Dify 前端体验与真正的 token 流没有区别。

5. **回答末尾的审计链不想要。** 启动时加 `--no-trace`（或 `MAKA_CHAT_TRACE=0`）。`/ask` 的结构化 `trace` 始终在。

6. **同一问题答案是否稳定？** 确定性模拟后端下（默认 `--seed 1`），相同预设 + 相同剖面 + 相同问题 → 相同答案内容，只有耗时字段会变。接 LM Studio 后能否复现取决于模型温度（配置默认 `temperature: 0.0`）。

7. **第一次请求特别慢。** `/retrieval` 与含 KG 的预设首次使用要建图 + embedding；用 `--warmup` 预热，或先跑一次 `python scripts/build_kg.py`。

8. **端口 8000 起不来（Windows：`WinError 10013`）。** 该端口可能落在 Hyper-V/WinNAT 的保留段里（`netsh interface ipv4 show excludedportrange protocol=tcp` 可查）。换 `--port 8800` 之类的空闲端口，并同步改 Dify 侧所有地址与 `openapi.yaml` 的 `servers[0].url`（可重新生成：`python scripts/serve_maka.py --write-openapi integrations/dify/openapi.yaml --public-base-url http://host.docker.internal:8800`）。

9. **浏览器直连桥接。** CORS 已全开（`Access-Control-Allow-Origin: *`），`/docs` 页面可直接在浏览器里打开。

## 安全提示

桥接默认监听 `0.0.0.0` 且不带鉴权，适合本机 / 可信内网。放到网络可达的位置前，请至少加 `--api-key`；数据（合成测量数据、知识图谱、审计链）全部保存在本仓库本地，不向外部发送。
