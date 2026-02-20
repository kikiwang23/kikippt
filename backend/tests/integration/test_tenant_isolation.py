"""集成测试：租户 A 与 B 各上传不同模板；列出模板时仅看到本租户的。"""
import io
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pptx import Presentation
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.api.main import app
from src.db.models import Base

_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
Base.metadata.create_all(_engine)
_Session = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


def _get_test_session():
    return _Session()


def _minimal_pptx_bytes():
    prs = Presentation()
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


@pytest.fixture
def client():
    with patch("src.api.routers.templates.get_session", _get_test_session):
        yield TestClient(app)


def test_tenant_a_and_b_template_isolation(client):
    """租户 A、B 各上传模板，GET /templates 仅返回本租户的。"""
    body = _minimal_pptx_bytes()
    # A 上传
    r1 = client.post(
        "/api/v1/templates/upload",
        headers={"X-Tenant-Id": "tenant-a"},
        files={"file": ("a.pptx", body, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    assert r1.status_code == 200
    a_id = r1.json().get("template_id")
    assert a_id
    # B 上传
    r2 = client.post(
        "/api/v1/templates/upload",
        headers={"X-Tenant-Id": "tenant-b"},
        files={"file": ("b.pptx", body, "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
    )
    assert r2.status_code == 200
    b_id = r2.json().get("template_id")
    assert b_id
    # A 列表面仅含 A 的
    list_a = client.get("/api/v1/templates", headers={"X-Tenant-Id": "tenant-a"})
    assert list_a.status_code == 200
    templates_a = list_a.json().get("templates", [])
    ids_a = [t["template_id"] for t in templates_a]
    assert a_id in ids_a
    assert b_id not in ids_a
    # B 列表面仅含 B 的
    list_b = client.get("/api/v1/templates", headers={"X-Tenant-Id": "tenant-b"})
    assert list_b.status_code == 200
    templates_b = list_b.json().get("templates", [])
    ids_b = [t["template_id"] for t in templates_b]
    assert b_id in ids_b
    assert a_id not in ids_b
