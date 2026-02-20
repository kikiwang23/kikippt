"""
渲染引擎：读取 .pptx 模板或从空创建，按 SlideContent 填充占位符与图表（PRD §4.2）。
"""
from pathlib import Path
from io import BytesIO

from pptx import Presentation
from pptx.util import Inches, Pt

from src.models.outline import SlideContent, ChartData


def render_pptx(
    template_path: str | Path | None,
    slide_contents: list[SlideContent],
    output_path: str | Path | None = None,
) -> bytes:
    """
    根据模板与单页内容列表生成 .pptx 字节。template_path 为 None 时从空演示创建。
    """
    if template_path and Path(template_path).exists():
        prs = Presentation(str(template_path))
        default_layout = prs.slide_layouts[0]
    else:
        prs = Presentation()
        default_layout = prs.slide_layouts[0]

    for sc in sorted(slide_contents, key=lambda x: x.slide_index):
        slide = prs.slides.add_slide(default_layout)
        for shape in slide.shapes:
            if shape.has_text_frame and sc.placeholders:
                for key, value in sc.placeholders.items():
                    if key.lower() in shape.name.lower() or not shape.text.strip():
                        shape.text = value
                        break
                else:
                    shape.text = next(iter(sc.placeholders.values()), "")

        if sc.chart_data and sc.chart_data.has_chart:
            _add_chart_to_slide(slide, sc.chart_data)

    buf = BytesIO()
    prs.save(buf)
    buf.seek(0)
    data = buf.getvalue()
    if output_path:
        Path(output_path).write_bytes(data)
    return data


def _add_chart_to_slide(slide, chart_data: ChartData):
    """在幻灯片上添加图表。简化实现：仅占位。"""
    pass
