# API Contracts: 模板上传与解析 (US2)

**Branch**: 001-agentslide-core | **Plan**: [../plan.md](../plan.md)

## 模板上传与解析

- 租户通过请求头 `X-Tenant-Id` 标识；未提供时按项目约定使用默认租户或返回 4xx。

### POST /api/v1/templates/upload

**请求**

- **Method**: `POST`
- **Path**: `/api/v1/templates/upload`
- **Headers**: `X-Tenant-Id`（必填或默认）
- **Body**: `multipart/form-data`
  - `file` (file, required): .pptx 或 .potx 文件
- **Response**: 200 + JSON
  - `template_id` (string): 模板唯一标识
  - `name` (string, optional): 模板名称（可取自文件名）
  - `layouts` (array): 版式列表，每项：
    - `name` (string): 版式名称
    - `placeholders` (array): 占位符列表，每项 `{ "name": string, "type": "text" | "picture" | "chart" | "other" }`
- **Error**: 4xx（如非 .pptx/.potx、解析失败）+ 可读、可操作错误信息（FR-007）

## 契约测试建议

- 上传合法 .pptx，断言 200、JSON 含 `template_id`、`layouts` 为数组；至少一个 layout 含 `placeholders` 数组。
- 上传非 pptx 文件或损坏文件，断言 4xx。
