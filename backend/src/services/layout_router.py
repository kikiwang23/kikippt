"""版式路由：根据 SlideContent 内容块与是否含图表，从模板解析结果中匹配 matched_layout_name。"""
from src.models.outline import SlideContent


def match_layout(slide_content: SlideContent, available_layouts: list[str]) -> str:
    """
    从可用版式列表中选最合适的一个。简化实现：有图表则优先带 Chart 的版式，否则 Title and Content。
    """
    if not available_layouts:
        return "Title and Content"
    has_chart = slide_content.chart_data and slide_content.chart_data.has_chart
    for name in available_layouts:
        if has_chart and "chart" in name.lower():
            return name
    for name in available_layouts:
        if "title" in name.lower() and "content" in name.lower():
            return name
    return available_layouts[0]
