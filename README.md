# AgentSlide

企业级多智能体 PPT 生成引擎：从「一句话简报」到可编辑 .pptx，支持多租户品牌模板与 RAG 知识库。

## 本地开发（Docker 免装库）

1. **启动依赖服务**（在仓库根目录）：
   ```bash
   docker compose up -d
   ```
   当前提供 **PostgreSQL**（端口 5432）。RAG 服务 **RAGFlow** 需按 [官方文档](https://github.com/infiniflow/ragflow/tree/main/docker) 单独部署后，将 `RAGFLOW_API_URL` 指向该实例。

2. **后端**（依赖由 [Poetry](https://python-poetry.org/) 管理，避免版本冲突）：
   ```bash
   cd backend
   poetry install
   poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
   ```
   API 文档：http://localhost:8000/docs

3. **前端**：
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   应用：http://localhost:3000

## 环境变量

- **后端**：`DATABASE_URL`（PostgreSQL，默认 `postgresql+asyncpg://agentslide:agentslide_dev@localhost:5432/agentslide`）、`RAGFLOW_API_URL`（可选）、`LLM_API_KEY` / `LLM_BASE_URL`（兼容 OpenAI 的 API）。
- **前端**：`NEXT_PUBLIC_API_BASE`（默认 `http://localhost:8000`）。

详见 `specs/001-agentslide-core/quickstart.md`。

## 规格与任务

- 需求与架构：`PROJECT_PRD.md`、`specs/001-agentslide-core/spec.md`
- 实施计划：`specs/001-agentslide-core/plan.md`、`tasks.md`
