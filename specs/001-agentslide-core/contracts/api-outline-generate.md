# API Contracts: 大纲与生成

**Branch**: 001-agentslide-core | **Plan**: [../plan.md](../plan.md)

## 租户上下文

- 所有接口在实现时须按租户隔离。
- 租户标识建议通过请求头或认证 Token 传递（如 `X-Tenant-Id` 或 JWT claim），具体与认证方案一致后再定。

## 1. 生成大纲

**请求**

- **Method**: `POST`
- **Path**: `/api/v1/outline`（或 `/outline`，以项目为准）
- **Body**: JSON
  - `prompt` (string, required): 用户输入的简报（目的、受众、要点等）
  - `tenant_id` (string, optional): 若未从上下文注入则显式传
- **Response**: 200 + JSON
  - 结构符合 PRD §4.1 全局大纲：`presentation_id`, `theme`, `tenant_id`, `global_style`, `slides_outline`（数组，每项含 `slide_index`, `title`, 以及要点等）
- **Error**: 4xx/5xx + 可读错误信息（符合 FR-007、宪章 UX 一致性）

## 2. 按大纲生成并导出 PPTX

**请求**

- **Method**: `POST`
- **Path**: `/api/v1/generate`（或 `/generate`）
- **Body**: JSON
  - `presentation_id` (string, required): 来自大纲接口
  - `outline` (object, required): 与大纲接口返回结构一致，或仅传 `presentation_id` 由服务端取已存大纲
  - `tenant_id` (string, optional): 若未从上下文注入则显式传
- **Response**: 
  - **Success**: 200 + `Content-Type: application/vnd.openxmlformats-officedocument.presentationml.presentation`，Body 为 .pptx 二进制；或 202 + `task_id`，再通过 `GET /api/v1/presentations/{id}/download` 下载（异步实现时）
  - **Partial failure**: 按 FR-007 返回明确错误或部分结果说明（如 207 或 4xx + 描述失败页）
- **Error**: 4xx/5xx + 可读、可操作错误信息

## 3. 下载已生成的演示（可选，异步时使用）

- **Method**: `GET`
- **Path**: `/api/v1/presentations/{presentation_id}/download`
- **Headers**: 租户上下文
- **Response**: 200 + .pptx 二进制；404 未就绪或不存在；410 已过期（若有时效策略）

## 契约测试建议

- 对 `POST /outline`：给定固定 prompt，校验返回 JSON 含必填字段且 `slides_outline` 为数组。
- 对 `POST /generate`：给定合法 outline + 测试用模板，校验返回为合法 .pptx（或 202 + 可轮询）。
- 租户隔离：同一 outline 不同 tenant_id 时仅能访问本租户模板与知识库。
