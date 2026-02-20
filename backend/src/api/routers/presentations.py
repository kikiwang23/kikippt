"""GET /api/v1/presentations/{id}/download 占位。"""
from fastapi import APIRouter, Depends

from src.api.deps import get_tenant_id

router = APIRouter(prefix="/presentations", tags=["presentations"])


@router.get("/{presentation_id}/download")
async def download_presentation(
    presentation_id: str,
    tenant_id: str = Depends(get_tenant_id),
):
    """下载已生成的 .pptx（占位：返回 501）。"""
    return {"detail": "Not implemented yet", "presentation_id": presentation_id, "tenant_id": tenant_id}
