"""POST /api/v1/generate：按大纲生成 .pptx 并返回二进制。"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from src.api.deps import get_tenant_id
from src.config import get_settings
from src.models.outline import PresentationOutline, SlideOutlineItem
from src.services.writer import generate_slide_contents
from src.services.pptx_engine import render_pptx

router = APIRouter(prefix="/generate", tags=["generate"])


@router.post("")
async def generate_pptx(
    body: dict,
    tenant_id: str = Depends(get_tenant_id),
):
    """Body: presentation_id, outline。返回 .pptx 二进制。"""
    settings = get_settings()
    presentation_id = body.get("presentation_id")
    outline_data = body.get("outline")
    if not outline_data:
        raise HTTPException(status_code=400, detail="请提供 outline。")
    try:
        slides_data = outline_data.get("slides_outline", [])
        outline = PresentationOutline(
            presentation_id=outline_data.get("presentation_id", presentation_id or ""),
            theme=outline_data.get("theme", ""),
            tenant_id=outline_data.get("tenant_id", tenant_id),
            global_style=outline_data.get("global_style", ""),
            slides_outline=[
                SlideOutlineItem(**s) for s in slides_data
            ],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"outline 格式无效: {e}") from e
    if len(outline.slides_outline) > settings.max_slides:
        raise HTTPException(
            status_code=400,
            detail=f"单次生成页数不能超过 {settings.max_slides} 页，请简化大纲。",
        )
    contents = generate_slide_contents(
        outline,
        llm_base_url=settings.llm_base_url,
        llm_api_key=settings.llm_api_key,
        tenant_id=tenant_id,
    )
    pptx_bytes = render_pptx(None, contents)
    return Response(
        content=pptx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": "attachment; filename=presentation.pptx"},
    )
