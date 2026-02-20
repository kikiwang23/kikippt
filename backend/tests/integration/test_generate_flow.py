"""集成测试：从 outline 到下载的完整流程（Planner + Writer 或 Mock）。"""
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app, headers={"X-Tenant-Id": "tenant-001"})


def test_outline_then_generate_flow():
    """调用 outline 得到 presentation_id，再调用 generate 得到 .pptx。"""
    outline_resp = client.post(
        "/api/v1/outline",
        json={"prompt": "三页简单汇报：封面、概述、总结"},
    )
    assert outline_resp.status_code == 200
    outline_data = outline_resp.json()
    pid = outline_data["presentation_id"]
    assert pid

    gen_resp = client.post(
        "/api/v1/generate",
        json={"presentation_id": pid, "outline": outline_data},
    )
    assert gen_resp.status_code == 200
    assert len(gen_resp.content) > 100
    assert b"PK" in gen_resp.content[:10]  # .pptx 是 zip
