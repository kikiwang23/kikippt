"""FastAPI 依赖：租户上下文等。"""
from fastapi import Header, HTTPException

DEFAULT_TENANT = "default"


def get_tenant_id(x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id")) -> str:
    """从 Header X-Tenant-Id 解析租户；未提供时使用默认租户（开发可放宽，生产可改为 4xx）。"""
    if x_tenant_id is not None and x_tenant_id.strip():
        return x_tenant_id.strip()
    return DEFAULT_TENANT


def require_tenant_id(x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id")) -> str:
    """要求必须提供租户，否则 4xx。"""
    if not x_tenant_id or not x_tenant_id.strip():
        raise HTTPException(
            status_code=400,
            detail="缺少租户标识，请提供 Header: X-Tenant-Id",
        )
    return x_tenant_id.strip()
