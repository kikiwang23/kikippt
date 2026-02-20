"""契约测试：知识库文档上传 API — 按 tenant_id 隔离，断言 200、含 doc_id/status/tenant_id。"""
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_post_knowledge_upload_returns_200_and_tenant_scope():
    """POST /api/v1/knowledge/upload 返回 200，JSON 含 doc_id 或 status、tenant_id 与请求一致。"""
    resp = client.post(
        "/api/v1/knowledge/upload",
        headers={"X-Tenant-Id": "tenant-a"},
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "tenant_id" in data
    assert data["tenant_id"] == "tenant-a"
    assert "status" in data
    assert data.get("doc_id") or data.get("status") in ("uploaded", "skipped", "indexing")


def test_post_knowledge_upload_isolates_tenant():
    """不同 X-Tenant-Id 上传，响应中 tenant_id 与请求一致。"""
    for tid in ("tenant-p", "tenant-q"):
        resp = client.post(
            "/api/v1/knowledge/upload",
            headers={"X-Tenant-Id": tid},
            files={"file": ("doc.txt", b"content", "text/plain")},
        )
        assert resp.status_code == 200, resp.text
        assert resp.json().get("tenant_id") == tid


def test_post_knowledge_upload_rejects_unsupported_type():
    """不支持的文件类型返回 4xx。"""
    resp = client.post(
        "/api/v1/knowledge/upload",
        headers={"X-Tenant-Id": "default"},
        files={"file": ("x.xyz", b"data", "application/octet-stream")},
    )
    assert resp.status_code == 400, resp.text
