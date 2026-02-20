"""
RAGFlow 客户端：按 tenant 创建/使用 dataset，上传文档；未配置 RAGFLOW_API_URL 时降级为 stub。
租户隔离：每个 tenant_id 对应一个 dataset（name=tenant_<sanitized>），上传与检索仅在该 dataset 内。
"""
from __future__ import annotations

import re
import uuid
from typing import Any

import httpx

from src.config import get_settings


def _sanitize_dataset_name(tenant_id: str) -> str:
    """RAGFlow dataset name 仅允许下划线、数字、字母。"""
    s = re.sub(r"[^a-zA-Z0-9_]", "_", tenant_id.strip())
    return (s or "default")[:64]


def ensure_dataset(tenant_id: str) -> str | None:
    """
    确保该租户在 RAGFlow 中有对应 dataset，返回 dataset_id。
    未配置 RAGFlow 时返回 None（调用方按 stub 处理）。
    """
    settings = get_settings()
    base = (settings.ragflow_api_url or "").rstrip("/")
    key = settings.ragflow_api_key or ""
    if not base or not key:
        return None
    name = f"tenant_{_sanitize_dataset_name(tenant_id)}"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    # 先尝试列出同名 dataset
    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.get(f"{base}/api/v1/datasets", headers=headers, params={"name": name})
            if r.status_code == 200:
                data = r.json()
                if data.get("code") == 0 and data.get("data"):
                    lst = data["data"]
                    if isinstance(lst, list) and lst:
                        return lst[0].get("id")
            # 创建
            r2 = client.post(f"{base}/api/v1/datasets", headers=headers, json={"name": name})
            if r2.status_code == 200:
                d = r2.json()
                if d.get("code") == 0 and d.get("data"):
                    dat = d["data"]
                    return dat.get("id") if isinstance(dat, dict) else None
    except Exception:
        pass
    return None


def upload_document(tenant_id: str, file_bytes: bytes, filename: str) -> dict[str, Any]:
    """
    将文档上传到该租户的 RAGFlow dataset。
    返回 {"doc_id": str, "status": str, "tenant_id": str}；
    未配置 RAGFlow 时返回 status="skipped", doc_id="stub-<uuid>"。
    """
    settings = get_settings()
    base = (settings.ragflow_api_url or "").rstrip("/")
    key = settings.ragflow_api_key or ""
    out: dict[str, Any] = {"tenant_id": tenant_id, "doc_id": "", "status": "skipped"}

    if not base or not key:
        out["doc_id"] = f"stub-{uuid.uuid4().hex[:12]}"
        return out

    dataset_id = ensure_dataset(tenant_id)
    if not dataset_id:
        out["doc_id"] = f"stub-{uuid.uuid4().hex[:12]}"
        out["status"] = "skipped"
        return out

    headers = {"Authorization": f"Bearer {key}"}
    try:
        with httpx.Client(timeout=60.0) as client:
            r = client.post(
                f"{base}/api/v1/datasets/{dataset_id}/documents",
                headers=headers,
                files={"file": (filename, file_bytes)},
            )
            if r.status_code != 200:
                out["status"] = "error"
                out["detail"] = r.text[:500]
                return out
            data = r.json()
            if data.get("code") == 0:
                # 响应可能含 document id 列表
                ids = data.get("data") or []
                out["doc_id"] = ids[0] if isinstance(ids, list) and ids else data.get("data", "")
                out["status"] = "uploaded"
            else:
                out["status"] = "error"
                out["detail"] = data.get("message", "")
    except Exception as e:
        out["status"] = "error"
        out["detail"] = str(e)[:500]
    return out


def retrieve(tenant_id: str, question: str, top_k: int = 3) -> list[str]:
    """
    按问题检索该租户知识库，返回匹配的 chunk 文本列表（供 Writer 注入 Prompt）。
    未配置 RAGFlow 或无 dataset 时返回 []。
    """
    settings = get_settings()
    base = (settings.ragflow_api_url or "").rstrip("/")
    key = settings.ragflow_api_key or ""
    if not base or not key:
        return []
    dataset_id = ensure_dataset(tenant_id)
    if not dataset_id:
        return []
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.post(
                f"{base}/api/v1/retrieval",
                headers=headers,
                json={"question": question[:500], "dataset_ids": [dataset_id]},
            )
            if r.status_code != 200:
                return []
            data = r.json()
            if data.get("code") != 0 or not data.get("data"):
                return []
            chunks = data.get("data", {}).get("chunks") or []
            texts = [c.get("content", "").strip() for c in chunks[:top_k] if c.get("content")]
            return [t for t in texts if t]
    except Exception:
        return []
