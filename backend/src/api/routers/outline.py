"""POST /api/v1/outline：接收 prompt，调 Planner，返回大纲 JSON。"""
from fastapi import APIRouter, Depends, HTTPException

from src.api.deps import get_tenant_id
from src.config import get_settings
from src.services.planner import generate_outline

router = APIRouter(prefix="/outline", tags=["outline"])


class OutlineRequest:
    def __init__(self, prompt: str | None = None):
        self.prompt = prompt or ""


@router.post("")
async def create_outline(
    body: dict,
    tenant_id: str = Depends(get_tenant_id),
):
    """生成大纲。Body: { \"prompt\": \"用户简报\" }。空/极短 prompt 返回 400。"""
    prompt = (body.get("prompt") or "").strip()
    if len(prompt) < 2:
        raise HTTPException(
            status_code=400,
            detail="请提供至少一句话的简报内容（prompt）。",
        )
    settings = get_settings()
    outline = generate_outline(
        prompt=prompt,
        tenant_id=tenant_id,
        llm_base_url=settings.llm_base_url,
        llm_api_key=settings.llm_api_key,
        llm_model_id=settings.get_llm_model_id(),
    )
    return outline.model_dump()
