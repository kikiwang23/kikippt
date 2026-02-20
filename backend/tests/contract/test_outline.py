"""契约测试：POST /api/v1/outline — 固定 prompt + tenant_id，断言 200、JSON 含 presentation_id/theme/slides_outline 且 slides_outline 为数组。"""
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app, headers={"X-Tenant-Id": "tenant-001"})


def test_post_outline_returns_200_and_structure():
    """POST /api/v1/outline 返回 200，且 JSON 含 presentation_id, theme, slides_outline（数组）。"""
    resp = client.post(
        "/api/v1/outline",
        json={"prompt": "向华东区大客户汇报 2024 年度销售业绩，突出三大亮点"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "presentation_id" in data
    assert "theme" in data
    assert "slides_outline" in data
    assert isinstance(data["slides_outline"], list)
