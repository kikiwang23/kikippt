"""POST /api/v1/knowledge/upload：租户上传知识库文档，写入 RAGFlow（按 tenant 隔离）。"""
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from src.api.deps import get_tenant_id
from src.services.ragflow_client import upload_document

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

ALLOWED_SUFFIXES = (".pdf", ".docx", ".doc", ".pptx", ".txt", ".md")


@router.post("/upload")
async def upload_knowledge_document(
    file: UploadFile,
    tenant_id: str = Depends(get_tenant_id),
):
    """
    上传知识库文档（PDF/Word/PPTX/TXT/MD），按 tenant_id 写入 RAGFlow dataset。
    未配置 RAGFlow 时返回 200 且 status=skipped、doc_id=stub-xxx（便于联调）。
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="请选择要上传的文件。")
    suf = Path(file.filename).suffix.lower()
    if suf not in ALLOWED_SUFFIXES:
        raise HTTPException(
            status_code=400,
            detail=f"仅支持 {', '.join(ALLOWED_SUFFIXES)}，当前为 {suf}。",
        )
    try:
        body = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"读取文件失败：{e!s}。") from e
    if len(body) < 1:
        raise HTTPException(status_code=400, detail="文件为空。")

    result = upload_document(tenant_id, body, file.filename or "unnamed")
    return result
