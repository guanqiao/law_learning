# UI主题配置
"""
主题和颜色配置 - 统一的配色方案
采用蓝色系，专业、清晰
"""

# 颜色方案
COLORS = {
    # 主色
    "primary": "#2c5aa0",
    "primary_dark": "#1e4480",
    "primary_light": "#4a90d9",

    # 辅助色
    "success": "#28a745",
    "danger": "#dc3545",
    "warning": "#f0ad4e",
    "info": "#17a2b8",

    # 中性色
    "white": "#ffffff",
    "light": "#f8f9fa",
    "light_gray": "#e9ecef",
    "gray": "#adb5bd",
    "dark_gray": "#6c757d",
    "dark": "#343a40",
    "black": "#212529",

    # 背景
    "bg_main": "#f5f6fa",
    "bg_content": "#ffffff",
    "bg_nav": "#f8f9fa",
    "bg_card": "#ffffff",
    "bg_highlight": "#fff3cd",

    # 文本
    "text_main": "#2c3e50",
    "text_secondary": "#6c757d",
    "text_light": "#ffffff",
    "text_muted": "#adb5bd",

    # 边框
    "border_light": "#dee2e6",
    "border_normal": "#ced4da",

    # 其他
    "link": "#0d6efd",
    "correct": "#198754",
    "wrong": "#dc3545",
}

# 字体配置
FONT_TITLE = ("Microsoft YaHei UI", 14, "bold")
FONT_HEADING = ("Microsoft YaHei UI", 11, "bold")
FONT_BODY = ("Microsoft YaHei UI", 10)
FONT_SMALL = ("Microsoft YaHei UI", 9)
FONT_BUTTON = ("Microsoft YaHei UI", 10)
FONT_OPTION = ("Microsoft YaHei UI", 10)
FONT_CONTENT = ("Microsoft YaHei UI", 10)

# 尺寸配置
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 700

NAV_WIDTH = 200
HEADER_HEIGHT = 56
FOOTER_HEIGHT = 32

PADDING_SMALL = 5
PADDING_NORMAL = 10
PADDING_LARGE = 15
PADDING_XLARGE = 20


def get_color(key):
    """安全获取颜色"""
    return COLORS.get(key, "#000000")


def get_font(kind="body"):
    """获取字体"""
    fonts = {
        "title": FONT_TITLE,
        "heading": FONT_HEADING,
        "body": FONT_BODY,
        "small": FONT_SMALL,
        "button": FONT_BUTTON,
        "option": FONT_OPTION,
        "content": FONT_CONTENT,
    }
    return fonts.get(kind, FONT_BODY)
