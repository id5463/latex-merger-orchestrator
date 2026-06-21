# 开源库收藏清单 & Wiki 摘要

> 全部 15 个库已 Star（GitHub API）+ Clone 到 `libs/` 目录
> 所有 Wiki 摘要由 [DeepWiki](https://deepwiki.com) 自动生成

---

## 1. pydantic/pydantic ⭐ | pip
```
pip install pydantic
```

**是什么**：Python 数据验证库，用类型注解做验证和序列化。V2 核心用 Rust（pydantic-core），性能极高。

**核心**：`BaseModel` 定义结构化数据 → Python 层生成 CoreSchema → Rust 引擎验证。支持 strict/lax 双模式、JSON Schema 生成、插件系统。

**用途**：所有数据模型的基础。

---

## 2. pydantic/pydantic-ai ⭐ 17.5k | `libs/pydantic-ai/`
```
pip install pydantic-ai
```

**是什么**：Pydantic 团队的 GenAI Agent 框架。Provider 无关（OpenAI/Anthropic/Gemini/DeepSeek），类型安全。

**核心组件**：
- `Agent`：中央编排器，管理工具/指令/模型交互
- `Model`：抽象基类，统一各 LLM 提供商接口
- `RunContext`：依赖注入 + 状态管理
- `pydantic-graph`：图状态机库，驱动 agent 循环

**关键能力**：MCP、持久化执行（Temporal/DBOS）、streaming structured output、多 Agent 协作。

**用途**：所有子 Agent 的基座。

---

## 3. google/adk-python ⭐ 20k | `libs/adk-python/`
```
pip install google-adk
```

**是什么**：Google 的 Agent Development Kit V2。Code-first Python 框架，引入图工作流引擎。

**核心组件**：
- `BaseAgent` → `LlmAgent`：Agent 类型体系
- Workflow 引擎（BaseNode 接口）：组合确定性执行流
- Task API：Agent 间委托 + HITL 支持
- OpenTelemetry 原生追踪
- MCP、BigQuery、OpenAPI 工具支持
- 模块级 API（懒加载）减少启动开销

**用途**：编排层参考。

---

## 4. openai/openai-python ⭐ | pip
```
pip install openai
```

**是什么**：OpenAI 官方 Python SDK。从 OpenAPI 规范自动生成，类型安全。

**三层架构**：
- `OpenAI` / `AsyncOpenAI` 客户端 → 同步/异步
- `BaseClient` → HTTP 基础设施、重试、错误处理
- 资源层：`client.chat.completions` / `client.responses` / `client.beta.assistants`

**关键特性**：自动重试、SSE 流式、分页、结构化输出、Workload Identity。

**用途**：LLM 调用入口。

---

## 5. openai/tiktoken ⭐ | pip
```
pip install tiktoken
```

**是什么**：OpenAI 的快速 BPE tokenizer。全 Rust 核心，3-6× 比同类快。

**三层架构**：Python 封装（`get_encoding` / `encoding_for_model`）→ PyO3 桥接 → Rust 核心

**可用编码**：`cl100k_base`（GPT-3.5/4）、`o200k_base`（GPT-4o/o1/o3）、`gpt2`、`r50k_base`。

**用途**：Token 计数，触发上下文压缩。

---

## 6. assafelovic/gpt-researcher ⭐ 27.5k | `libs/gpt-researcher/`
```
pip install gpt-researcher
```

**是什么**：自主深度研究 Agent。Planner + Execution 模式，并行子查询，带引用报告。

**核心流程**：
1. ResearchConductor 查询分解 → 并行子查询
2. BrowserManager（WorkerPool）并行抓取
3. ContextManager 压缩去噪
4. ReportGenerator 合成报告（Markdown/PDF/DOCX）

**关键能力**：MCP Server 内置、25+ LLM、混合数据源（Web+本地文档）、多 Agent 模式。

**用途**：Research Agent 引擎。

---

## 7. chopratejas/headroom ⭐ 9.5k | `libs/headroom/`
```
pip install headroom
```

**是什么**：LLM 上下文优化层。50-90% token 节省，无损精度。

**Transform Pipeline**：CacheAligner → ContentRouter → 专用压缩器
- **SmartCrusher**（Rust）：JSON/Tool 输出压缩
- **Kompress**（ModernBERT）：ML 文本压缩
- **CodeAwareCompressor**：AST 感知代码裁剪（tree-sitter）
- **CCR**（Compress-Cache-Retrieve）：压缩可逆，LLM 可回取原文

**集成**：透明代理 / SDK / 单函数 `headroom.compress()` / Agno 框架包装。

**用途**：上下文超限自动压缩。

---

## 8. plastic-labs/honcho ⭐ 4.7k | `libs/honcho/`
```
pip install honcho-ai
```

**是什么**：开源 AI 原生记忆库。跨会话状态持久化。

**数据模型**：Workspace（隔离）→ Peer（实体）→ Session（线程）→ Message（数据单元）→ Collection（事实容器）

**两层架构**：
- API 层（FastAPI）：同步 CRUD + 自然语言查询（Dialectic API）
- Deriver 层：后台 LLM 推理 → 提取结论 → 嵌入存储

**用途**：子 Agent 记忆系统。

---

## 9. anthropics/skills ⭐ 146k | `libs/skills/`

**是什么**：Anthropic 的 Agent Skills 参考实现。定义 `SKILL.md` 开放标准。
规范：https://agentskills.io/specification

**Skill 格式**：YAML frontmatter（name + description）+ Markdown 指令。Claude 运行时动态加载。

**包含**：Document Skills（docx/pdf/pptx/xlsx 生产级）、Creative & Design、Development & Technical、Enterprise & Communication。

**部署**：Claude Code（`/plugin install`）、Claude.ai、Claude API。

**用途**：你的技能系统标准。

---

## 10. modelcontextprotocol/python-sdk ⭐ 官方 | pip
```
pip install mcp
```

**是什么**：MCP 官方 Python SDK。四层架构：

- **FastMCP**：装饰器 API（`@mcp.tool()` / `@mcp.resource()`）
- **Server**：低级 handler 注册
- **ClientSession**：客户端请求/响应
- **Transport**：stdio / SSE / Streamable HTTP

**协议**：JSON-RPC 2.0 + Pydantic 类型系统。Streamable HTTP 生产推荐。

**用途**：工具/Skills 标准化接入。

---

## 11. Textualize/rich ⭐ | pip
```
pip install rich
```

**是什么**：终端美化库。`Console` 类为中央协调器。

**能力**：彩色文本、表格、进度条、Markdown、语法高亮、Traceback 增强、Live 更新、logging 集成。

**平台**：Linux/macOS/Windows（含 Windows Terminal 真彩）。

**用途**：CLI 流式输出渲染。

---

## 12. tiangolo/typer ⭐ | pip
```
pip install typer
```

**是什么**：FastAPI 作者出品，基于 Click 的 CLI 框架。Pydantic 原生集成、自动 help 生成。

**用途**：`orchestrator run "..."` CLI 入口。

---

## 13. qdrant/qdrant-client ⭐ | pip
```
pip install qdrant-client
```

**是什么**：Qdrant 向量数据库 Python 客户端。

**三种模式**：
- Remote：REST（HTTP/2）+ gRPC（`prefer_grpc`），双协议
- Local：进程内运行，零配置，文件锁
- FastEmbed 集成：自动向量化，无需手动管理

**用途**：语义缓存、上下文向量化存储。

---

### 语义缓存（自建）
方案：openai embedding → Qdrant 相似搜索 → 阈值 0.92。
原因：现有缓存库星数低（GPTCache 8.1k 但 2 年未更新），自建 ~50 行更可靠。

---

## 14. omnilib/aiosqlite ⭐ | pip
```
pip install aiosqlite
```

**是什么**：asyncio → SQLite 桥接。复制 `sqlite3` 模块 API，全部异步化。

**原理**：每个连接启动专用后台线程 + 请求队列，确保不阻塞事件循环。

**用途**：溯源事件异步记录。

---

## 15. daeisbae/open-repo-wiki ⭐ 302 | `libs/open-repo-wiki/`

**是什么**：唯一开源的 Code Wiki 工具。GitHub 仓库 → 自动生成 Wiki 文档。

**技术栈**：Next.js 15 + Tailwind + PostgreSQL + Google AI/OpenAI/Ollama。

**架构**：Serverless AWS（CloudFront → API Gateway → Lambda → ECS Fargate）。支持 Docker 本地部署。

**用途**：预研 Agent——接入任何新库前自动生成功能摘要。

---

## 其他 Code Wiki 工具

| 工具 | 地址 | 说明 |
|---|---|---|
| **Google Code Wiki** | `codewiki.google/github.com/{owner}/{repo}` | Gemini 驱动，自动生成文档+架构图+可对话 |
| **DeepWiki** | `deepwiki.com` | Devin 产品，"GitHub 的 Deep Research" |
| **智谱 Zai** | `zai-org/z-ai-sdk-python` | 智谱大模型代码理解平台 |

---

## 本地仓库清单

```
libs/
├── pydantic-ai/       231 MB  — Agent 基座
├── headroom/           73 MB  — 上下文压缩
├── adk-python/         32 MB  — 编排框架参考
├── gpt-researcher/     22 MB  — 深度搜索引擎
├── honcho/             17 MB  — Agent 记忆
├── skills/             10 MB  — Skills 标准
├── open-repo-wiki/      1 MB  — 仓库 Wiki 生成
```

---

## 依赖清单（pyproject.toml）

```toml
[project]
dependencies = [
    "openai>=1.80",
    "pydantic>=2.10",
    "pydantic-ai>=0.0.30",
    "typer>=0.15",
    "rich>=13.0",
    "gpt-researcher>=0.14",
    "headroom>=0.1",
    "honcho-ai>=0.2",
    "qdrant-client>=1.13",
    "tiktoken>=0.8",
    "aiosqlite>=0.22",
    "mcp>=1.0",
    "pyyaml>=6.0",
]
```
