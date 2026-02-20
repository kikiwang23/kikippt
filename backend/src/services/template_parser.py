"""
模板解析：使用 python-pptx 解析 .pptx/.potx，输出版式名 → 占位符列表（name, type）。
与 data-model § 模板解析结果 对齐。
"""
from __future__ import annotations

import io
from typing import Any

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

# 占位符类型映射为契约约定的 text | picture | chart | other
PLACEHOLDER_TYPE_MAP = {
    "TITLE": "text",
    "BODY": "text",
    "CENTER_TITLE": "text",
    "CENTER_BODY": "text",
    "OBJECT": "other",
    "CHART": "chart",
    "TABLE": "other",
    "PICTURE": "picture",
    "CLIP_ART": "picture",
    "BITMAP": "picture",
    "MEDIA": "other",
    "FOOTER": "text",
    "HEADER": "text",
    "SLIDE_NUMBER": "text",
    "DATE": "text",
    "SUBTITLE": "text",
}


def _placeholder_type(shape: Any) -> str:
    """从 shape 推断占位符类型。"""
    if shape.shape_type != MSO_SHAPE_TYPE.PLACEHOLDER:
        return "other"
    try:
        ph_type = shape.placeholder_format.type
        name = getattr(ph_type, "name", None) or str(ph_type)
        return PLACEHOLDER_TYPE_MAP.get(name, "other")
    except Exception:
        return "other"


def parse_pptx(file_bytes: bytes) -> list[dict[str, Any]]:
    """
    解析 .pptx/.potx 字节，返回版式列表。
    每项: {"name": str, "placeholders": [{"name": str, "type": "text"|"picture"|"chart"|"other"}]}
    """
    prs = Presentation(io.BytesIO(file_bytes))
    layouts_out = []
    seen = set()
    for layout in prs.slide_layouts:
        name = layout.name or f"Layout_{layout.slide_layout_id}"
        if name in seen:
            continue
        seen.add(name)
        placeholders = []
        for shape in layout.placeholders:
            ph_name = getattr(shape, "name", None)
            if not ph_name and hasattr(shape, "placeholder_format"):
                ph_name = f"Placeholder_{shape.placeholder_format.idx}"
            ph_name = ph_name or "Placeholder_0"
            ph_type = _placeholder_type(shape)
            placeholders.append({"name": ph_name, "type": ph_type})
        layouts_out.append({"name": name, "placeholders": placeholders})
    return layouts_out
