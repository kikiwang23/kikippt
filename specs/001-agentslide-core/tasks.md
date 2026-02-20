# Tasks: AgentSlide 企业级多智能体 PPT 生成引擎

**Input**: Design documents from `specs/001-agentslide-core/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: 宪章要求关键路径有自动化测试；本任务列表包含契约测试与集成测试，以覆盖 outline、generate、租户隔离与导出流程。

**Organization**: 按 User Story 分组，便于按 P1→P2→P3 独立实现与验证。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 可并行（不同文件、无依赖）
- **[Story]**: US1 / US2 / US3
- 路径以 plan.md 为准：`backend/`、`frontend/` 在仓库根目录

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 项目骨架、Docker 依赖、前后端初始化与代码规范

- [x] T001 按 plan 创建目录结构：`backend/src/{models,services,api,db}`、`backend/tests/{contract,integration,unit}`、`frontend/src/{components,pages,services}`、`frontend/tests/`
- [x] T002 添加 `docker-compose.yml`（仓库根）：PostgreSQL 服务、RAGFlow 服务；暴露端口与卷配置；README 或 quickstart 说明先 `docker compose up -d`
- [x] T003 初始化 backend：Python 3.10+ 项目，`requirements.txt` 含 **LangChain**（[langchain-ai/langchain](https://github.com/langchain-ai/langchain) 最新版，如 `langchain`, `langchain-openai` 或 `langchain-community`）、FastAPI、python-pptx 等；入口 `backend/src/api/main.py`
- [x] T004 初始化 frontend：Next.js + TypeScript，Tailwind、Zustand、Shadcn UI，入口与 API base 配置
- [x] T005 [P] 配置 backend 代码规范：Ruff + Black，`backend/pyproject.toml` 或等价
- [x] T006 [P] 配置 frontend 代码规范：ESLint + Prettier

**Checkpoint**: 可启动空后端与前端，Docker 可拉起 PostgreSQL 与 RAGFlow

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 数据库、API 骨架、租户上下文、错误与日志；所有 User Story 依赖此阶段完成

**⚠️ CRITICAL**: 未完成前不得开始 US1/US2/US3 开发

- [x] T007 搭建 PostgreSQL  schema 与迁移（如 Alembic）：租户表、演示/大纲元数据表、模板元数据表；所有表含 `tenant_id` 或等价
- [x] T008 配置后端环境与连接：`DATABASE_URL`、`RAGFLOW_API_URL`（及鉴权）；`.env.example` 与文档
- [x] T009 实现后端 API 路由骨架：FastAPI app、CORS、健康检查路由（如 `/health`）；`backend/src/api/` 下 outline、generate、presentations 路由占位
- [x] T010 [P] 实现租户上下文：中间件或依赖从 Header/Token 解析 `tenant_id` 并注入请求；未提供时返回 4xx 或使用默认租户（按项目约定）
- [x] T011 [P] 创建基础 Pydantic 模型（与 data-model 对齐）：`PresentationOutline`、`SlideOutline`、`SlideContent`（含 placeholders、chart_data、speaker_notes）；放在 `backend/src/models/`
- [x] T012 配置统一错误处理与日志：FastAPI 异常处理器返回可读 JSON（符合 FR-007）；结构化日志记录请求与关键步骤
- [x] T013 实现渲染引擎核心：`backend/src/services/pptx_engine.py` — 读取 .pptx 模板、按版式添加幻灯片、按 SlideContent 填充占位符与图表（python-pptx）；支持 PRD §4.2 单页结构

**Checkpoint**: 数据库可连接、API 可调、渲染引擎可接受 outline + 单页 JSON 产出 .pptx（可用假数据验证）

---

## Phase 3: User Story 1 - 从一句话简报生成可编辑汇报 PPT (P1) 🎯 MVP

**Goal**: 用户输入简报 → 生成大纲 → 按大纲生成每页内容 → 渲染为 .pptx 并下载；产出可在本地编辑。

**Independent Test**: 给定一句简报与一个已配置模板，完成「输入 → 生成 → 下载 .pptx」并在本地编辑标题/图表即通过。

### Tests for User Story 1

> 先写测试并确认失败，再实现

- [x] T014 [P] [US1] 契约测试：`POST /api/v1/outline` — 固定 prompt + tenant_id，断言 200、JSON 含 `presentation_id`/`theme`/`slides_outline` 且 `slides_outline` 为数组；`backend/tests/contract/test_outline.py`
- [x] T015 [P] [US1] 契约测试：`POST /api/v1/generate` — 合法 outline + tenant_id，断言 200 且响应为合法 .pptx（或 202 + 可轮询）；使用测试用模板；`backend/tests/contract/test_generate.py`
- [x] T016 [US1] 集成测试：从 outline 到下载的完整流程（含 Planner + Writer 调用或 Mock）；`backend/tests/integration/test_generate_flow.py`

### Implementation for User Story 1

- [x] T017 [US1] 实现 Planner 服务：`backend/src/services/planner.py` — **基于 LangChain（最新版 [langchain-ai/langchain](https://github.com/langchain-ai/langchain)）** 封装 LLM 调用与链；Prompt 输出 PRD §4.1 全局大纲 JSON，Pydantic 校验与重试
- [x] T018 [US1] 实现 Writer 服务：`backend/src/services/writer.py` — **基于 LangChain** 封装单页生成（LLM + 结构化输出）；按大纲并发生成每页 SlideContent（PRD §4.2）；MVP 可用同一 LLM API 按页调用；可配置并发上限与超时；知识库为空时降级不检索（RAG 可选）
- [x] T019 [US1] 实现版式路由：`backend/src/services/layout_router.py` — 根据 SlideContent 内容块与是否含图表，从模板解析结果中匹配 `matched_layout_name`
- [x] T020 [US1] 实现 `POST /api/v1/outline`：接收 prompt（+ tenant_id），调 Planner，持久化大纲（可选），返回大纲 JSON；空/极短 prompt 返回 4xx 与可操作提示
- [x] T021 [US1] 实现 `POST /api/v1/generate`：接收 presentation_id（+ outline 或从库取）、tenant_id；按 tenant 取模板；并发生成 SlideContent；调用 pptx_engine 渲染；返回 .pptx 或 202 + task_id；部分页失败时按 FR-007 返回明确错误或部分结果
- [x] T022 [US1] 前端：对话输入组件与页面 — 收集汇报目的/受众/要点，调用 `POST /outline`，展示加载与错误（FR-007）
- [x] T023 [US1] 前端：调用 `POST /generate` 并触发 .pptx 下载；按钮与错误/重试提示
- [x] T024 [US1] 单次生成页数上限（如 50）：超限时返回 4xx 与明确说明；配置化

**Checkpoint**: US1 可独立验收 — 输入简报 → 下载 .pptx → 本地可编辑

---

## Phase 4: User Story 2 - 租户管理品牌模板与专属知识库 (P2)

**Goal**: 租户上传品牌模板与历史文档；系统解析模板版式/占位符、将文档入 RAGFlow；生成时仅使用该租户的模板与知识库。

**Independent Test**: 上传模板 + 一份历史文档后发起生成；PPT 使用该模板版式，且至少一页体现知识库内容。

### Tests for User Story 2

- [x] T025 [P] [US2] 契约测试：模板上传与解析 API — 上传 .pptx/.potx，断言返回版式列表与占位符；`backend/tests/contract/test_templates.py`
- [x] T026 [P] [US2] 契约测试或集成：知识库文档上传（RAGFlow 或代理 API），断言按 tenant_id 隔离；`backend/tests/contract/test_knowledge.py` 或 integration
- [x] T027 [US2] 集成测试：租户 A 与 B 各上传不同模板；生成时仅使用各自模板与知识库；`backend/tests/integration/test_tenant_isolation.py`

### Implementation for User Story 2

- [x] T028 [P] [US2] 实现 Tenant、BrandTemplate、Layout/Placeholder 持久化模型与存储（PostgreSQL）；`backend/src/models/` 与 `backend/src/db/` 或 ORM
- [x] T029 [US2] 实现模板解析：`backend/src/services/template_parser.py` — 使用 python-pptx 解析 .potx/.pptx，输出版式名 → 占位符列表（name, type）；存库并关联 tenant_id
- [x] T030 [US2] 实现模板上传 API：租户上传模板文件，解析后存元数据与文件引用；解析失败返回 4xx 与可操作提示（FR-007）
- [x] T031 [US2] 实现 RAGFlow 客户端：`backend/src/services/ragflow_client.py` — 按 tenant 创建/使用 dataset 或应用，上传文档、检索；租户隔离通过 RAGFlow API 参数或 dataset 区分
- [x] T032 [US2] 实现知识库文档上传 API：接收租户上传的 PDF/Word/PPTX，调用 RAGFlow 或先解析再入 RAGFlow；返回解析/索引状态
- [x] T033 [US2] Writer 服务集成 RAG：生成单页时按页主题向 RAGFlow 检索该租户知识库，将检索结果注入 Prompt；无结果时降级为不增强
- [x] T034 [US2] 前端：租户资产配置页 — 上传模板、上传知识文档；展示已解析版式与占位符、上传状态与错误

**Checkpoint**: US2 可独立验收 — 上传模板与文档后，生成结果使用该模板且内容可体现 RAG

---

## Phase 5: User Story 3 - 大纲预览与一键导出 (P3)

**Goal**: 用户先看到层级化大纲（主题 + 各页标题/要点），再一键导出 .pptx；生成中部分失败时有明确提示与重试或部分结果。

**Independent Test**: 输入简报后先见大纲树，点击导出获得与大纲一致的 .pptx；模拟某页失败时界面有明确提示。

### Tests for User Story 3

- [ ] T035 [US3] 集成测试：前端大纲展示 + 导出流程 — 从 outline 到下载；可选：模拟部分页失败时 API 返回与前端展示；`frontend/tests/` 或 E2E

### Implementation for User Story 3

- [ ] T036 [US3] 前端：大纲树组件 — 接收 outline JSON，展示主题 + 各页标题/要点（层级化）；`frontend/src/components/OutlineTree.tsx` 或等价
- [ ] T037 [US3] 前端：生成流程整合 — 输入简报 → 调 outline → 展示大纲树 → 「导出 PPTX」调 generate → 下载；加载与空状态明确
- [ ] T038 [US3] 后端：部分失败处理 — generate 中某页超时/失败时返回 207 或 4xx，Body 含失败页列表与建议（重试/简化页数）；前端展示该信息与重试按钮
- [ ] T039 [US3] 可选：`GET /api/v1/presentations/{id}/download` — 异步生成时轮询后由此接口下载 .pptx；404/410 明确提示

**Checkpoint**: US3 可独立验收 — 大纲可见、一键导出、失败可感知可操作

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 文档、规范、安全与 quickstart 验证

- [ ] T040 [P] 更新 README 与 quickstart：Docker 先启动 PostgreSQL + RAGFlow，再启动 backend/frontend；环境变量列表与最小验证步骤
- [ ] T041 [P] 后端单元测试补充：`backend/tests/unit/` — 渲染引擎、版式路由、Pydantic 模型等关键逻辑
- [ ] T042 代码与依赖清理：移除未用依赖；确保 Ruff/Black、ESLint/Prettier 通过
- [ ] T043 按 quickstart.md 做一次端到端验证：Docker up → 后端 → 前端 → 输入简报 → 大纲 → 导出 .pptx → 本地编辑

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: 无依赖，可立即开始
- **Phase 2 (Foundational)**: 依赖 Phase 1 完成；**阻塞**所有 User Story
- **Phase 3 (US1)**: 依赖 Phase 2；无其他 Story 依赖
- **Phase 4 (US2)**: 依赖 Phase 2；可与 US1 共用基础，独立可测
- **Phase 5 (US3)**: 依赖 Phase 2；依赖 US1 的 outline/generate 与前端页面，但验收焦点为大纲展示与导出体验
- **Phase 6 (Polish)**: 依赖 US1 至少完成，建议 US2/US3 完成后执行

### User Story Dependencies

- **US1 (P1)**: Phase 2 完成后即可开发；可先 Mock 模板或使用默认模板跑通
- **US2 (P2)**: Phase 2 完成后即可开发；模板与 RAG 接入后 US1 生成质量提升，但 US1 可无 US2 独立交付
- **US3 (P3)**: 依赖 US1 的 outline 与 generate 接口及前端入口；可与 US1 同迭代实现（大纲树 + 导出按钮）

### Within Each User Story

- 测试先写并确认失败，再实现对应功能
- 模型/实体 → 服务 → API → 前端
- 每 Story 完成后在 Checkpoint 做独立验证

### Parallel Opportunities

- T005 与 T006 可并行；T010 与 T011 可并行
- T014 与 T015 可并行；T025 与 T026 可并行
- T028 与后续 US2 实现可部分并行（模型先于服务）
- T040 与 T041 可并行

---

## Implementation Strategy

### MVP First (US1 Only)

1. 完成 Phase 1 + Phase 2
2. 完成 Phase 3（US1）
3. **停步验证**：独立测试 US1（输入 → 下载 .pptx → 本地编辑）
4. 再推进 US2（模板与 RAG）、US3（大纲树与导出体验）

### Incremental Delivery

1. Setup + Foundational → 基础就绪
2. US1 → 验收 → MVP 可演示
3. US2 → 验收 → 多租户模板与知识库可用
4. US3 → 验收 → 大纲预览与导出体验完整
5. Polish → 文档与 quickstart 验证

---

## Notes

- [P] 表示可并行（不同文件、无交叉依赖）
- [US1/US2/US3] 用于追溯需求与验收
- 所有 API 与存储均按 tenant_id 隔离（FR-008）
- 错误与边界按 FR-007、宪章 UX 一致性处理
