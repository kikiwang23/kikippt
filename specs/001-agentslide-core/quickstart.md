# Quickstart: 001-agentslide-core

**Branch**: 001-agentslide-core | **Plan**: [plan.md](./plan.md)

## 前提

- Python 3.10+，Node.js 18+（或按项目约定）
- **Docker**（用于数据库与 RAG，无需本地安装 PostgreSQL 或向量库）
- 后端与前端依赖已安装（见项目根目录 `README.md` 或各子项目说明）

## 1. 启动依赖服务（Docker）

**先启动数据库与 RAG，再启动应用。**

```bash
# 在仓库根目录
docker compose up -d
# 或仅启动所需服务，例如：
# docker compose up -d postgres ragflow
```

- **PostgreSQL**: 用于租户、任务、模板元数据等；连接串由 `DATABASE_URL` 提供（见 `.env.example`）。
- **RAGFlow**: 用于租户知识库与 RAG 检索；后端通过 `RAGFLOW_API_URL`（及必要鉴权）调用，无需本地安装向量库。

*若项目提供多个 compose 文件，请按 README 选择（如 `docker-compose.dev.yml`）。*

## 2. 后端（FastAPI）

```bash
# 从仓库根目录
cd backend
# 依赖由 Poetry 管理，安装并启动
poetry install
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

- API 文档: http://localhost:8000/docs  
- 健康检查: http://localhost:8000/health（若已实现）

## 3. 前端（Next.js）

```bash
cd frontend
# npm install（若尚未）
npm run dev
```

- 应用: http://localhost:3000（或终端提示的端口）

## 最小验证流程（MVP）

1. **可选**：通过 API 或管理界面上传一个 .pptx 模板（租户品牌模板），并确认解析出版式与占位符。
2. 在前端输入一句简报（如「向大客户汇报 2024 销售业绩，三大亮点」），触发生成大纲。
3. 查看大纲树，点击「导出 PPTX」。
4. 下载生成的 .pptx，在本地打开并编辑任意文本或图表，确认为可编辑格式。

## 环境变量（示例）

- **后端**: `LLM_API_KEY`、`LLM_BASE_URL`（或兼容 OpenAI 的端点）；`DATABASE_URL`（PostgreSQL，指向 Docker 中的库）；`RAGFLOW_API_URL`（及 RAGFlow 鉴权，若需要）。
- **前端**: `NEXT_PUBLIC_API_BASE` 指向后端（如 http://localhost:8000）。

*具体变量名以仓库内 `.env.example` 或文档为准；本 quickstart 在实现后可由团队更新为可执行步骤。*
