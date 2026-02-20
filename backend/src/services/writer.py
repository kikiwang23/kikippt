"""
Writer 服务：基于 LangChain 封装单页生成（LLM + 结构化输出），按大纲并发生成 SlideContent（PRD §4.2）。
MVP：可用同一 LLM API 按页调用；知识库为空时降级不检索；T033：按页主题向 RAGFlow 检索并注入内容。
"""
from src.models.outline import PresentationOutline, SlideContent, ChartData, SlideOutlineItem


def _slide_to_content(
    slide: SlideOutlineItem,
    theme: str,
    llm_base_url: str,
    llm_api_key: str,
    rag_context: str = "",
) -> SlideContent:
    """单页大纲 -> 单页内容（Mock：无 LLM 时填占位文案）；有 rag_context 时追加到正文或备注。"""
    content = "\n".join(slide.bullets) if slide.bullets else f"（{theme} - 第{slide.slide_index}页）"
    if rag_context:
        content = content.rstrip() + "\n\n【知识库参考】\n" + rag_context.strip()
    notes = rag_context.replace("\n", " ").strip()[:500] if rag_context else ""
    return SlideContent(
        slide_index=slide.slide_index,
        matched_layout_name="Title and Content",
        placeholders={
            "Title": slide.title,
            "Content": content,
        },
        chart_data=None,
        speaker_notes=notes,
    )


def _get_rag_context(tenant_id: str, theme: str, slide: SlideOutlineItem) -> str:
    """按页主题检索租户知识库，返回拼接后的参考文本；无结果时返回空。"""
    from src.services.ragflow_client import retrieve

    query = f"{theme} {slide.title}".strip()
    if not query:
        return ""
    chunks = retrieve(tenant_id, query, top_k=3)
    return "\n".join(chunks).strip() if chunks else ""


async def generate_slide_contents_async(
    outline: PresentationOutline,
    llm_base_url: str = "",
    llm_api_key: str = "",
    tenant_id: str = "",
    max_concurrency: int = 5,
) -> list[SlideContent]:
    """
    按大纲并发生成每页 SlideContent。MVP：同步 Mock；有 RAG 时按页检索并注入。
    """
    if not outline.slides_outline:
        return []
    tid = tenant_id or outline.tenant_id
    results = []
    for s in outline.slides_outline:
        rag = _get_rag_context(tid, outline.theme, s)
        results.append(
            _slide_to_content(s, outline.theme, llm_base_url, llm_api_key, rag_context=rag)
        )
    return results


def generate_slide_contents(
    outline: PresentationOutline,
    llm_base_url: str = "",
    llm_api_key: str = "",
    tenant_id: str = "",
) -> list[SlideContent]:
    """同步版：按大纲生成每页内容；按页向 RAGFlow 检索租户知识库并注入，无结果时降级不增强。"""
    if not outline.slides_outline:
        return []
    tid = tenant_id or outline.tenant_id
    return [
        _slide_to_content(
            s,
            outline.theme,
            llm_base_url,
            llm_api_key,
            rag_context=_get_rag_context(tid, outline.theme, s),
        )
        for s in outline.slides_outline
    ]
