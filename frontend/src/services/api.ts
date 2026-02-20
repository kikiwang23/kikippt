export const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

export type SlideOutlineItem = { slide_index: number; title: string; bullets: string[] };
export type OutlineResponse = {
  presentation_id: string;
  theme: string;
  tenant_id: string;
  global_style?: string;
  slides_outline: SlideOutlineItem[];
};

async function handleNotOk(res: Response, defaultMsg: string): Promise<never> {
  const err = await res.json().catch(() => ({ detail: res.statusText }));
  const msg = err.detail ?? defaultMsg;
  if (res.status === 404) {
    throw new Error("后端未响应 (404)。请确认：1) 后端已启动（backend 目录下运行 run.bat）；2) 接口地址为 " + API_BASE);
  }
  throw new Error(msg);
}

export async function createOutline(prompt: string, tenantId: string): Promise<OutlineResponse> {
  const res = await fetch(`${API_BASE}/api/v1/outline`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Tenant-Id": tenantId },
    body: JSON.stringify({ prompt }),
  });
  if (!res.ok) return handleNotOk(res, "生成大纲失败");
  return res.json();
}

export async function generatePptx(
  presentationId: string,
  outline: OutlineResponse,
  tenantId: string
): Promise<Blob> {
  const res = await fetch(`${API_BASE}/api/v1/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Tenant-Id": tenantId },
    body: JSON.stringify({ presentation_id: presentationId, outline }),
  });
  if (!res.ok) return handleNotOk(res, "生成 PPT 失败");
  return res.blob();
}

/** 检查后端是否可用 */
export async function checkBackendHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`, { method: "GET", cache: "no-store" });
    return res.ok;
  } catch {
    return false;
  }
}

/** 模板上传：返回 template_id, name, layouts */
export async function uploadTemplate(file: File, tenantId: string): Promise<{
  template_id: string;
  name: string;
  layouts: { name: string; placeholders: { name: string; type: string }[] }[];
}> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/api/v1/templates/upload`, {
    method: "POST",
    headers: { "X-Tenant-Id": tenantId },
    body: form,
  });
  if (!res.ok) return handleNotOk(res, "模板上传失败");
  return res.json();
}

/** 模板列表（当前租户） */
export async function listTemplates(tenantId: string): Promise<{
  templates: { template_id: string; name: string; layouts: unknown[] }[];
}> {
  const res = await fetch(`${API_BASE}/api/v1/templates`, {
    headers: { "X-Tenant-Id": tenantId },
  });
  if (!res.ok) return handleNotOk(res, "获取模板列表失败");
  return res.json();
}

/** 知识库文档上传：返回 doc_id, status, tenant_id */
export async function uploadKnowledge(file: File, tenantId: string): Promise<{
  doc_id: string;
  status: string;
  tenant_id: string;
  detail?: string;
}> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/api/v1/knowledge/upload`, {
    method: "POST",
    headers: { "X-Tenant-Id": tenantId },
    body: form,
  });
  if (!res.ok) return handleNotOk(res, "知识库上传失败");
  return res.json();
}
