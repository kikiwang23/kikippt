# Implementation Plan: AgentSlide 企业级多智能体 PPT 生成引擎

**Branch**: `001-agentslide-core` | **Date**: 2025-02-20 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/001-agentslide-core/spec.md`

## Summary

实现从「一句话简报」到「可编辑 .pptx」的端到端闭环：对话收集目的与受众 → 大模型生成结构化大纲 → 按大纲并发生成每页内容（可选 RAG 增强）→ 用企业品牌模板渲染为原生 PPTX。技术路线采用 PRD 混合架构：前端对话与大纲预览、后端 **LangChain（最新版）** 做 Agent/LLM 编排、FastAPI 暴露 API、python-pptx 原生渲染；MVP 阶段 Writer 可用大模型 API 替代本地小模型以先跑通流程。

## Technical Context

**Language/Version**: Python 3.10+ (backend), TypeScript (frontend, Next.js)  
**Primary Dependencies**: FastAPI, python-pptx, **LangChain**（必须使用最新版 [langchain-ai/langchain](https://github.com/langchain-ai/langchain) 做 LLM/Agent 编排：Planner、Writer、与模型/工具链的链式调用与集成）；兼容 OpenAI 的大模型 API（如 DeepSeek）；Next.js, React, Tailwind CSS, Zustand, Shadcn UI  
**Storage**: PostgreSQL（租户、任务、元数据）与 RAGFlow（RAG/知识库）均通过 **Docker** 提供，开发环境无需本地安装数据库或向量服务；仓库提供 `docker-compose`（或等价）一键启动。  
**Testing**: pytest (backend), Jest/React Testing Library (frontend)；契约测试与集成测试覆盖核心 Pipeline 与 API  
**Target Platform**: Web（浏览器）；后端可部署于 Linux 服务器或容器  
**Project Type**: Web（frontend + backend 分离）  
**Performance Goals**: 典型 10–20 页演示在数分钟内完成生成与打包；并发生成单页以控制端到端延迟  
**Constraints**: 租户数据隔离；生成/导出失败须返回明确错误；模板与知识库解析失败须可感知  
**Scale/Scope**: 多租户；单次生成页数设上限（如 50 页）并在超限时明确提示

### 本地开发：Docker 依赖（免本地装库）

- **数据库**: PostgreSQL 通过 Docker 启动（如 `docker-compose up -d postgres` 或项目内 compose 定义）；应用连接由 `DATABASE_URL` 配置，开发者无需在本机安装 PostgreSQL。
- **RAG**: 使用 **RAGFlow** 作为 RAG/知识库服务，同样通过 Docker 启动（官方或项目内 compose）；后端通过 RAGFlow API 完成文档解析、切块、检索，按租户隔离（RAGFlow 内通过 dataset/应用维度或请求参数区分 tenant）。开发者无需本地安装向量库或自建 RAG 管线。
- **交付物**: 仓库需提供 `docker-compose.yml`（或等价的 `docker compose` 配置），包含至少：PostgreSQL 服务、RAGFlow 服务；可选 Redis 等。README 或 quickstart 中说明「先启动 Docker 中的数据库与 RAGFlow，再启动后端与前端」。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Verify alignment with `.specify/memory/constitution.md`:

- **Code Quality**: 后端采用 Ruff/Black，前端 ESLint/Prettier；命名与 PRD/领域术语一致；公开 API 与核心模块有文档/注释。
- **Testing Standards**: 渲染引擎、大纲生成、导出 Pipeline 与租户隔离有单元/集成或契约测试；关键路径（生成、导出）有自动化覆盖。
- **User Experience Consistency**: 错误信息可操作（重试、简化页数、检查模板）；加载与空状态明确；术语与 spec 一致。
- **Performance Requirements**: 页数上限与超时策略在实现中明确；并发生成与资源使用有界，避免 N+1 与无界队列。

## Project Structure

### Documentation (this feature)

```text
specs/001-agentslide-core/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 API/contract definitions
└── tasks.md             # Phase 2 output (/speckit.tasks - NOT by plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # Pydantic / 领域模型（Outline, SlideContent, Tenant 等）
│   ├── services/        # 渲染引擎、Planner、Writer、RAG 检索
│   ├── api/             # FastAPI 路由（outline, generate, export, assets）
│   └── db/              # 租户、模板、知识库存储抽象（可选 MVP 文件存储）
└── tests/
    ├── contract/
    ├── integration/
    └── unit/

frontend/
├── src/
│   ├── components/      # Chat、大纲树、导出按钮等
│   ├── pages/           # 生成页、租户配置页（若本特性含 US2）
│   └── services/       # API 客户端
└── tests/
```

**Structure Decision**: Web 应用；前后端分离。后端承载 Planner、Writer、渲染引擎与租户/模板/知识库管理；**LLM 与 Agent 编排统一通过 LangChain（最新版）实现**，便于链式调用、模型互换与后续扩展（如 LangGraph）。前端承载对话、大纲预览与一键导出。与 PRD 及 spec 的模块划分一致。

## Complexity Tracking

> 当前无宪章例外；若后续引入额外项目或复杂模式再在此表记录理由。

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none)    | —          | —                                   |
