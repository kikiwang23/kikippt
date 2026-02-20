"""
Planner 服务：基于 LangChain 封装 LLM 调用，输出 PRD §4.1 全局大纲 JSON。
"""
import json
import re
import uuid

from src.models.outline import PresentationOutline, SlideOutlineItem


def build_outline_chain(llm_base_url: str = "", llm_api_key: str = "", llm_model_id: str = ""):
    """构建大纲生成链（兼容 OpenAI 的 API，如 NVIDIA NIM / DeepSeek）。"""
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_openai import ChatOpenAI
    model = ChatOpenAI(
        model=llm_model_id or "z-ai/glm5",
        openai_api_key=llm_api_key or "dummy",
        openai_api_base=llm_base_url or "https://integrate.api.nvidia.com/v1",
        temperature=0.3,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个专业汇报大纲助手。根据用户的简报生成 JSON 格式的演示大纲。"
         "只输出一个 JSON 对象，包含：presentation_id(UUID)、theme、tenant_id、global_style、"
         "slides_outline(数组，每项含 slide_index(从1开始)、title、bullets(字符串数组))。不要 markdown 代码块。"),
        ("human", "用户简报：{prompt}"),
    ])
    return prompt | model  # type: ignore


def generate_outline(
    prompt: str,
    tenant_id: str,
    llm_base_url: str = "",
    llm_api_key: str = "",
    llm_model_id: str = "",
) -> PresentationOutline:
    """
    根据用户简报生成全局大纲。若未配置 LLM 则返回 Mock 数据以便联调。
    """
    if not (llm_api_key or llm_base_url):
        return _mock_outline(prompt, tenant_id)
    chain = build_outline_chain(
        llm_base_url=llm_base_url,
        llm_api_key=llm_api_key,
        llm_model_id=llm_model_id,
    )
    try:
        msg = chain.invoke({"prompt": prompt})
        text = msg.content if hasattr(msg, "content") else str(msg)
        data = _parse_outline_json(text)
        data["tenant_id"] = tenant_id
        if "presentation_id" not in data or not data["presentation_id"]:
            data["presentation_id"] = str(uuid.uuid4())
        return PresentationOutline(**data)
    except Exception:
        return _mock_outline(prompt, tenant_id)


def _parse_outline_json(text: str) -> dict:
    """从 LLM 输出中提取 JSON。"""
    text = re.sub(r"^```\w*\n?", "", text).strip()
    text = re.sub(r"\n?```\s*$", "", text)
    return json.loads(text)


def _mock_outline(prompt: str, tenant_id: str) -> PresentationOutline:
    """Mock 大纲：无 LLM 时返回固定结构。"""
    return PresentationOutline(
        presentation_id=str(uuid.uuid4()),
        theme=prompt[:50] if prompt else "汇报主题",
        tenant_id=tenant_id,
        global_style="corporate_blue",
        slides_outline=[
            SlideOutlineItem(slide_index=1, title="封面", bullets=[]),
            SlideOutlineItem(slide_index=2, title="概述", bullets=["要点一", "要点二"]),
            SlideOutlineItem(slide_index=3, title="总结", bullets=[]),
        ],
    )
