# Phase 0 Research: 001-agentslide-core

**Branch**: 001-agentslide-core | **Plan**: [plan.md](./plan.md)

## 目标

确认 PRD 技术选型与 spec 需求的可行性，识别关键依赖与风险，为 Phase 1 设计与任务拆分提供依据。

## 技术点与结论

### 1. 原生 PPTX 渲染（python-pptx）

- **结论**: 可行。python-pptx 支持读取模板、按版式添加幻灯片、填充文本与插入原生图表（可 Excel 编辑），与 PRD「非纯图片、数据可编辑」一致。
- **风险**: 模板版式与占位符命名需与「版式路由」约定一致；复杂版式或自定义占位符需解析并落数据模型（见 data-model）。
- **建议**: MVP 先支持标准 Title/Body/Chart 等常见版式，再扩展。

### 2. 编排与大纲生成（LangChain + Planner / LLM API）

- **结论**: 可行。**编排必须使用最新 LangChain**（[langchain-ai/langchain](https://github.com/langchain-ai/langchain)）统一管理 LLM 调用、Prompt 与链式流程；兼容 OpenAI 的 API（DeepSeek、OpenAI 等）通过 LangChain 集成；Planner 输出严格 JSON（PRD 4.1），用 Pydantic 校验与重试。
- **风险**: 不同模型对 JSON 格式的服从度不同；需 Guided Decoding 或后处理兜底。
- **建议**: 使用 LangChain 的 LCEL 或 Chain 封装 Planner；先单一模型跑通，再通过 LangChain 抽象切换 Provider。

### 3. 并发生成与单页结构（Writer + LangChain）

- **结论**: 可行。Writer 层同样基于 **LangChain** 封装单页生成（调用 LLM、结构化输出）；FastAPI 异步调度多页；单页 JSON 契约（PRD 4.2）；MVP 可用同一大模型 API 按页调用，替代本地小模型。
- **风险**: 并发度与限流需配置，避免上游 API 限流或成本激增。
- **建议**: 可配置并发上限与重试策略；单页超时则标记失败并纳入 FR-007 反馈；LangChain 便于后续接入 LangGraph 等进阶编排。

### 4. RAG 与租户知识库（RAGFlow + Docker）

- **结论**: 可行。采用 **RAGFlow** 作为 RAG 服务，通过 **Docker** 一键启动，无需本地安装向量库或自建解析/切块/检索管线。RAGFlow 提供文档解析、切块、嵌入与检索能力；后端通过其 API 上传文档、创建知识库（按租户隔离）、查询检索。租户隔离可在 RAGFlow 内用不同 dataset/应用或 API 参数区分。
- **风险**: MVP 若暂不接入 RAGFlow，可降级为「无 RAG」仍满足 US1；知识库为空时 spec 已允许降级。需确认 RAGFlow 的 API 与租户隔离方式（多 dataset 或单 dataset + 元数据过滤）。
- **建议**: Phase 1 定义「RAG 检索接口」与租户隔离契约；实现时后端只依赖 RAGFlow 的 HTTP API，不直接依赖 Qdrant/Milvus；本地与 CI 通过 Docker 启动 RAGFlow。

### 5. 租户与多租户隔离

- **结论**: 可行。所有「模板」「知识库」「生成任务」均带 tenant_id；存储与 API 层按 tenant_id 过滤。
- **风险**: 认证与 tenant_id 注入方式未在 spec 中固定，需在实现时约定（如 JWT claim 或 API key 绑定租户）。
- **建议**: 在 contracts 中明确「租户上下文」的传递方式（Header / Token），与后续认证模块对齐。

### 6. 前端：对话 + 大纲树 + 导出

- **结论**: 可行。Next.js + 状态管理（Zustand）+ Shadcn UI 满足 Chat、TreeView、按钮与错误展示；预览可先展示 JSON 或简化 HTML，再考虑服务端预览图。
- **风险**: 长生成任务的轮询或 SSE 需约定（plan 未强制，可后续在 contracts 细化）。

## 基础设施（Docker，免本地装库）

- **数据库**: PostgreSQL 使用 Docker 提供；项目提供 `docker-compose`（或等价）使开发者仅需 `docker compose up -d` 即可获得数据库，无需本机安装。
- **RAG**: RAGFlow 使用 Docker 提供；同上，一键启动后后端通过环境变量连接 RAGFlow API。具体镜像与 compose 配置以 RAGFlow 官方或项目内为准。

## 开放点（留 Phase 1 / 实现阶段）

- 认证与 tenant_id 的绑定方式（见上）。
- 单次生成页数上限的具体数值（如 50）与配置方式。
- 文档解析支持的格式优先级（.pptx / .pdf / .docx 的先后顺序）。
- RAGFlow 内租户隔离方式（每租户一 dataset vs 单 dataset + 元数据）。

## 参考资料

- PRD §2 技术栈、§4 数据契约、§5 MVP 步骤
- Spec: User Stories 1–3, FR-001–FR-008, Key Entities
- **编排栈**: 必须使用 [LangChain](https://github.com/langchain-ai/langchain)（最新版）做 Planner/Writer 的 LLM 链式调用与模型集成；文档见 [docs.langchain.com](https://docs.langchain.com)。
