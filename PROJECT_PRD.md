


太棒了！既然你已经有了**本地排版模板库**和**高质量汇报PPT（作为RAG知识库和微调语料）**，这意味着我们跨过了最难的“冷启动”阶段。支持多客户（多租户）的专属素材库，更是直接切中了B端SaaS/私有化部署的商业核心。

为了让你能直接用这段文本喂给 **Cursor、Windsurf 或 GitHub Copilot** 等 AI 编程工具进行项目初始化，我为你编写了一份**结构化、模块化、强类型定义**的《AgentSlide (暂定名) - 详细需求与架构说明书 (PRD & SRS)》。

你可以直接复制以下内容，作为 AI 编程的 **Master Prompt（系统级提示词）**。

---

# 📄 AgentSlide: 企业级多智能体 PPT 生成引擎 - 项目需求与架构说明书

## 1. 项目概述 (Project Overview)
**AgentSlide** 是一款面向专业工作场景（B端/商业汇报）的 PPT 生成 Agent。项目摒弃了“纯文生图”的不可控路线，采用 **“大模型定逻辑 + 本地小模型写文案 + RAG检索专属库 + Python 原生渲染”** 的混合架构（Hybrid Architecture）。
核心目标是生成**逻辑严密、数据图表完全可编辑、100%符合企业品牌视觉（VI）** 的专业级 `.pptx` 文件。

## 2. 技术栈选型 (Tech Stack)
为了兼容 AI 编程工具的最佳实践，建议采用以下主流现代技术栈：
*   **前端 (Frontend):** Next.js (React) + TypeScript + Tailwind CSS + Zustand (状态管理) + Shadcn UI (组件库)。
*   **后端 (Backend):** Python 3.10+ + FastAPI (提供高性能异步API)。
*   **AI/Agent 调度 (Orchestration):** 用最新的langchain （https://github.com/langchain-ai/langchain）+ vLLM (本地小模型推理加速)。
*   **数据库 & RAG:** PostgreSQL (关系型数据，存租户与订单) + Qdrant / Milvus (向量数据库，存高质量PPT语料)。
*   **PPT 渲染引擎:** `python-pptx` (操作原生 PPTX 对象) + Pandas、echarts等 (处理图表数据)。

---

## 3. 核心功能模块划分 (Core Modules)

### 模块一：多租户资产与知识库管理 (Tenant & Asset Management)
这是系统差异化竞争的核心，允许不同客户拥有自己的专属大脑。
*   **企业品牌库 (Brand Assets):** 允许租户上传 `.potx` 或 `.pptx` 模板文件。后端需利用 `python-pptx` 解析该模板包含的所有版式 (Slide Layouts) 和占位符 (Placeholders) 的名称与类型（如文本、图片、图表）。
*   **专属知识库 (Knowledge Base):** 租户上传过往优秀的工作汇报 PPT（PDF/Word/PPTX）。系统利用 OCR 和文档解析工具提取文本，切块 (Chunking) 后存入向量数据库，作为该租户特有的 RAG 数据源。

### 模块二：交互与大纲规划层 (Planner Agent - LLM API)
*   **Chat UI:** 类似 Notion AI 的对话界面。收集用户核心目的（如：受众是谁？要汇报哪三个核心业绩？）。
*   **生成大纲 (Outline Generation):** 调用推理能力强的大模型 API（如 DeepSeek-V3 / GPT-4o），结合 SCR（情境-冲突-解答）框架，生成 JSON 格式的全局大纲。

### 模块三：并发内容生成层 (Writer & Designer Agents - 本地小模型)
*   **并发调度 (Concurrency):** 根据大纲的页数（例如 15 页），FastAPI 启动 15 个异步任务。
*   **RAG 增强:** 每一页的主题，先去【专属知识库】检索相关的历史话术或真实数据。
*   **内容扩写:** 调用本地部署/微调的小模型（如 Qwen2.5-7B），约束其输出严格的单页 JSON 格式（采用 Guided Decoding 确保 JSON 不崩）。

### 模块四：动态排版与原生渲染层 (Render Engine)
*   **版式路由 (Layout Routing):** 纯代码逻辑。根据小模型生成的 JSON（看有几个内容块、有没有图表），自动匹配【企业品牌库】中最合适的 Slide Layout。
*   **数据绑定 (Data Binding):** 利用 `python-pptx` 将 JSON 中的文本填充到占位符中。如果是数据对比，直接生成原生的 PPT 柱状图/饼图（支持下载后右键在 Excel 中编辑）。

---

## 4. 核心数据结构契约 (Data Contracts / JSON Schema)
*请 AI 编程助手严格按照以下 JSON 结构进行前后端数据交互和 Pydantic 模型定义。*

### 4.1 全局大纲数据结构 (Planner Agent 输出)
```json
{
  "presentation_id": "uuid-1234",
  "theme": "2024年度大客户销售总结",
  "tenant_id": "tenant-001",
  "global_style": "corporate_blue",
  "slides_outline":
}
```

### 4.2 单页渲染数据结构 (Writer/Designer Agent 输出)
```json
{
  "slide_index": 2,
  "matched_layout_name": "Title_and_Two_Columns_With_Chart", 
  "placeholders": {
    "Title_1": "营收逆势增长20%，华东区贡献过半",
    "Text_Content_1":
  },
  "chart_data": {
    "has_chart": true,
    "chart_type": "bar",
    "categories":,
    "series": [
      {"name": "2023营收", "values":},
      {"name": "2024营收", "values":}
    ]
  },
  "speaker_notes": "各位领导，第二页是我们今年的核心盘。大家可以看到柱状图对比..."
}
```
## 5. MVP (最小可行性产品) 阶段开发路径指导 (For AI Coder)

为了快速跑通闭环，请 AI 助手按照以下 **Step-by-Step** 顺序生成代码：

*   **Step 1: 基础脚手架搭建**
    *   初始化 Next.js 前端和 FastAPI 后端。
    *   配置 CORS 和基础的 API 路由结构。
*   **Step 2: 核心渲染引擎开发 (最优先)**
    *   编写一个 Python 脚本 `pptx_engine.py`。
    *   实现功能：读取一个现成的 `.pptx` 模板，解析刚才定义的【4.2 单页渲染数据结构 JSON】，利用 `python-pptx` 将文本和假图表数据成功写入并生成新的 PPTX 文件。*（这一步验证了我们不走纯图片生成，而是走原生代码控制的可行性）。*
*   **Step 3: 大纲生成器 (Planner API)**
    *   接入 OpenAI 或兼容 OpenAI 格式的 API（如 DeepSeek）。
    *   编写 Prompt，实现根据用户输入的一句话，返回【4.1 全局大纲数据结构】的 JSON。
*   **Step 4: RAG 与本地内容生成器 (Writer Mock/API)**
    *   初期 MVP 阶段，可先用大模型 API 替代本地小模型，验证并发生成多页【4.2 结构】的能力。
    *   使用 Pydantic 强制约束 LLM 的输出格式。
*   **Step 5: 前后端联调**
    *   前端实现左侧大纲树（TreeView），右侧渲染预览（初期可先展示 JSON 数据或简化版 HTML 预览）。
    *   实现“一键导出 PPTX”按钮，调用后端的完整 Pipeline。

---


