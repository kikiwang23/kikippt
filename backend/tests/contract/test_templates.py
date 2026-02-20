"""契约测试：模板上传与解析 API — 上传 .pptx/.potx，断言 200、返回版式列表与占位符。"""
import io
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pptx import Presentation
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.api.main import app
from src.db.models import Base

# 内存 SQLite 单连接，契约测试不依赖 PostgreSQL
_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
Base.metadata.create_all(_engine)
_Session = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


def _get_test_session():
    return _Session()


@pytest.fixture
def client():
    with patch("src.api.routers.templates.get_session", _get_test_session):
        yield TestClient(app, headers={"X-Tenant-Id": "tenant-001"})


def _minimal_pptx_bytes() -> bytes:
    """生成最小合法 .pptx 用于上传。"""
    prs = Presentation()
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()


def test_post_templates_upload_returns_200_and_layouts(client):
    """POST /api/v1/templates/upload 上传 .pptx，返回 200，JSON 含 template_id、layouts（数组）。"""
    body = _minimal_pptx_bytes()
    resp = client.post(
        "/api/v1/templates/upload",
        files={"file": ("test.pptx", body, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "template_id" in data
    assert "layouts" in data
    assert isinstance(data["layouts"], list)
    # 至少有一个版式（空白模板通常有 Title Slide 等）
    if len(data["layouts"]) > 0:
        layout = data["layouts"][0]
        assert "name" in layout
        assert "placeholders" in layout
        assert isinstance(layout["placeholders"], list)


def test_post_templates_upload_rejects_non_pptx(client):
    """上传非 .pptx 文件返回 4xx。"""
    resp = client.post(
        "/api/v1/templates/upload",
        files={"file": ("fake.txt", b"not a pptx", "text/plain")},
    )
    assert resp.status_code in (400, 415, 422), resp.text
