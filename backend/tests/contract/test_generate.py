"""契约测试：POST /api/v1/generate — 合法 outline + tenant_id，断言 200 且响应为合法 .pptx（或 202）。"""
from fastapi.testclient import TestClient

from src.api.main import app

OUTLINE_PAYLOAD = {
    "presentation_id": "test-uuid-123",
    "theme": "2024年度销售总结",
    "tenant_id": "tenant-001",
    "global_style": "corporate_blue",
    "slides_outline": [
        {"slide_index": 1, "title": "封面", "bullets": []},
        {"slide_index": 2, "title": "业绩概览", "bullets": ["要点一", "要点二"]},
    ],
}

client = TestClient(app, headers={"X-Tenant-Id": "tenant-001"})


def test_post_generate_returns_200_pptx_or_202():
    """POST /api/v1/generate 返回 200 且 Content-Type 为 .pptx，或 202 可轮询。"""
    resp = client.post(
        "/api/v1/generate",
        json={
            "presentation_id": OUTLINE_PAYLOAD["presentation_id"],
            "outline": OUTLINE_PAYLOAD,
        },
    )
    assert resp.status_code in (200, 202), resp.text
    if resp.status_code == 200:
        content_type = resp.headers.get("content-type", "")
        assert "application/vnd.openxmlformats" in content_type or "octet-stream" in content_type
        assert len(resp.content) > 100  # 最小 .pptx 大小
