# Data Model: 001-agentslide-core

**Branch**: 001-agentslide-core | **Plan**: [plan.md](./plan.md)

## 概念实体（与 spec 对齐）

| 实体 | 说明 | 主要属性（逻辑） |
|------|------|------------------|
| **Tenant** | 租户 | 标识、名称、元数据；拥有独立品牌模板与知识库 |
| **Brand Template** | 企业品牌模板 | 租户内唯一标识、文件引用、解析后的版式列表与占位符定义 |
| **Layout** | 版式（属于某模板） | 版式名称、占位符列表（名称、类型：文本/图片/图表） |
| **Placeholder** | 占位符（属于某版式） | 名称、类型 |
| **Knowledge Base** | 租户知识库 | 租户内文档集合的抽象；具体为文档 + 块 + 向量索引 |
| **Knowledge Document** | 知识库内文档 | 租户内标识、来源文件、解析状态、切块后的块列表 |
| **Presentation Outline** | 全局大纲 | 演示 ID、主题、租户、全局风格、幻灯片概要列表 |
| **Slide Outline** | 单页大纲 | 页序、标题、要点（供 Writer 与版式路由使用） |
| **Slide Content** | 单页内容 | 页序、匹配版式名、占位符键值、图表数据、演讲备注 |
| **Generated Presentation** | 生成结果 | 演示 ID、文件存储引用、状态、租户、创建时间等 |

## 数据契约（与 PRD §4 对齐）

### 全局大纲（Planner 输出 / API 响应）

- `presentation_id`: 唯一标识（如 UUID）
- `theme`: 主题标题
- `tenant_id`: 租户标识
- `global_style`: 风格标识（可选，用于后续扩展）
- `slides_outline`: 数组；每项含 `slide_index`、`title`、`bullets` 或等价要点字段

### 单页内容（Writer 输出 / 渲染输入）

- `slide_index`: 页序（从 1 开始）
- `matched_layout_name`: 匹配的版式名称（与模板解析结果一致）
- `placeholders`: 键值对，键为占位符名称，值为文本或占位说明
- `chart_data`: 可选；`has_chart`、`chart_type`（如 bar/pie）、`categories`、`series`
- `speaker_notes`: 可选；演讲备注

### 模板解析结果（后端内部 / 可选 API）

- 模板内可用版式列表：`layout_name` → 占位符列表 `[{ name, type }]`
- 供版式路由与数据绑定时查找

## 存储与持久化（实现导向，可调）

- **租户、模板元数据、任务/演示元数据**: 关系型存储（**PostgreSQL**，通过 Docker 提供，开发环境无需本机安装）；租户隔离通过 `tenant_id` 过滤。
- **模板文件、生成后的 .pptx**: 对象存储或本地文件路径；记录在元数据中。
- **知识库**: 使用 **RAGFlow**（Docker 启动）承载文档解析、切块与检索；按 `tenant_id` 隔离（RAGFlow 内通过 dataset/应用或 API 参数区分）。文档元数据可存 PostgreSQL，块与检索由 RAGFlow API 完成。

## 与 User Stories 的对应

- **US1**: Presentation Outline → 多份 Slide Content → Generated Presentation（单文件 .pptx）。
- **US2**: Tenant + Brand Template（解析得 Layout/Placeholder）+ Knowledge Base（Document + 索引）。
- **US3**: 同一数据流；前端展示 Outline，导出时触发生成并返回 Generated Presentation。
