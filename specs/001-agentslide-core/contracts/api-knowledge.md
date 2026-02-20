# API Contracts: 知识库文档上传 (US2)

**Branch**: 001-agentslide-core | **Plan**: [../plan.md](../plan.md)

## 知识库文档上传

- 租户通过请求头 `X-Tenant-Id` 标识；按 tenant_id 隔离（仅写入/查询该租户对应 RAGFlow dataset）。

### POST /api/v1/knowledge/upload

**请求**

- **Method**: `POST`
- **Path**: `/api/v1/knowledge/upload`
- **Headers**: `X-Tenant-Id`（必填或默认）
- **Body**: `multipart/form-data`
  - `file` (file, required): 文档文件（如 PDF、Word、PPTX）
- **Response**: 200 + JSON
  - `doc_id` (string): 文档标识（RAGFlow 返回或本地 stub）
  - `status` (string): 如 "uploaded"、"indexing"、"skipped"（未配置 RAGFlow 时）
  - `tenant_id` (string, optional): 租户标识，便于断言隔离
- **Error**: 4xx（如不支持类型、RAGFlow 不可用且非 stub 模式）+ 可读错误信息（FR-007）

## 契约测试建议

- 上传合法文件，断言 200、JSON 含 `doc_id` 或 `status`、可含 `tenant_id`。
- 使用不同 X-Tenant-Id 上传，断言响应中 tenant_id 与请求一致（隔离）。
