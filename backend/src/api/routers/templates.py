"""模板上传与列表：租户上传 .pptx/.potx、按租户列出模板。"""
import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from src.api.deps import get_tenant_id
from src.db.models import Tenant, BrandTemplate
from src.db.session import get_session
from src.services.template_parser import parse_pptx

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("")
def list_templates(tenant_id: str = Depends(get_tenant_id)):
    """列出当前租户的模板（仅本租户，隔离）。"""
    session = get_session()
    try:
        rows = session.query(BrandTemplate).filter(BrandTemplate.tenant_id == tenant_id).all()
        return {
            "templates": [
                {
                    "template_id": t.id,
                    "name": t.name,
                    "layouts": json.loads(t.layouts_json) if t.layouts_json else [],
                }
                for t in rows
            ],
        }
    finally:
        session.close()

ALLOWED_CONTENT_TYPES = (
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "application/vnd.openxmlformats-officedocument.presentationml.template",
)
ALLOWED_SUFFIXES = (".pptx", ".potx")


@router.post("/upload")
async def upload_template(
    file: UploadFile,
    tenant_id: str = Depends(get_tenant_id),
):
    """
    上传品牌模板（.pptx/.potx），解析版式与占位符，存库并返回 template_id、layouts。
    解析失败返回 400 与可操作提示（FR-007）。
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="请选择要上传的文件。")
    suf = Path(file.filename).suffix.lower()
    if suf not in ALLOWED_SUFFIXES:
        raise HTTPException(
            status_code=400,
            detail=f"仅支持 .pptx 或 .potx 文件，当前为 {suf}。请上传 PowerPoint 模板或演示文稿。",
        )
    content_type = file.content_type or ""
    if content_type and content_type not in ALLOWED_CONTENT_TYPES:
        if "octet-stream" not in content_type:
            raise HTTPException(
                status_code=415,
                detail="不支持的文件类型，请上传 .pptx 或 .potx。",
            )
    try:
        body = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"读取文件失败：{e!s}。请重试。") from e
    if len(body) < 100:
        raise HTTPException(status_code=400, detail="文件过小或为空，不是有效的 .pptx/.potx。")

    try:
        layouts = parse_pptx(body)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"模板解析失败：{e!s}。请确认文件为有效的 PowerPoint 文件。",
        ) from e

    template_id = str(uuid.uuid4())
    name = Path(file.filename).stem or template_id

    # 落盘：backend/data/templates/{tenant_id}/{template_id}.pptx
    data_dir = Path(__file__).resolve().parents[3] / "data" / "templates" / tenant_id
    data_dir.mkdir(parents=True, exist_ok=True)
    file_path = data_dir / f"{template_id}.pptx"
    file_path.write_bytes(body)

    session = get_session()
    try:
        tenant = session.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            session.add(Tenant(id=tenant_id, name=tenant_id))
        template = BrandTemplate(
            id=template_id,
            tenant_id=tenant_id,
            name=name,
            file_path=str(file_path),
            layouts_json=json.dumps(layouts, ensure_ascii=False),
        )
        session.add(template)
        session.commit()
    except Exception as e:
        session.rollback()
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"保存模板失败：{e!s}。请稍后重试。") from e
    finally:
        session.close()

    return {
        "template_id": template_id,
        "name": name,
        "layouts": layouts,
    }
