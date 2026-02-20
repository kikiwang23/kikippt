"""全局大纲与单页大纲、单页内容（与 data-model / PRD §4 对齐）。"""
from typing import Any

from pydantic import BaseModel, Field


class SlideOutlineItem(BaseModel):
    """单页大纲项。"""
    slide_index: int = Field(..., ge=1)
    title: str = ""
    bullets: list[str] = Field(default_factory=list)


class PresentationOutline(BaseModel):
    """全局大纲（Planner 输出 / API 响应）。"""
    presentation_id: str
    theme: str
    tenant_id: str
    global_style: str = ""
    slides_outline: list[SlideOutlineItem] = Field(default_factory=list)


class ChartData(BaseModel):
    """图表数据（PRD §4.2）。"""
    has_chart: bool = False
    chart_type: str = "bar"  # bar, pie, etc.
    categories: list[str] = Field(default_factory=list)
    series: list[dict[str, Any]] = Field(default_factory=list)


class SlideContent(BaseModel):
    """单页内容（Writer 输出 / 渲染输入）。"""
    slide_index: int = Field(..., ge=1)
    matched_layout_name: str = ""
    placeholders: dict[str, str] = Field(default_factory=dict)
    chart_data: ChartData | None = None
    speaker_notes: str = ""
