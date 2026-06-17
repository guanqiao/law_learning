# 页面基类
"""
BasePage: 所有功能页面的抽象基类
提供统一的构建接口和通用工具方法
"""

import tkinter as tk
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY


class BasePage:
    """页面基类"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, on_status_update=None):
        """
        :param parent: 父容器 (tk.Frame 或 tk.Tk)
        :param data_manager: DataManager 实例
        :param progress_manager: ProgressManager 实例
        :param app_state: AppState 实例
        :param on_status_update: 状态栏更新回调函数
        """
        self.parent = parent
        self.data_manager = data_manager
        self.progress_manager = progress_manager
        self.app_state = app_state
        self.on_status_update = on_status_update

        # 主容器
        self.frame = tk.Frame(parent, bg=COLORS["bg_content"])
        self._content_built = False

    def build(self):
        """构建页面内容 - 子类必须实现"""
        raise NotImplementedError("Subclasses must implement build()")

    def refresh(self):
        """刷新页面 - 子类可选实现"""
        pass

    def show(self):
        """显示页面"""
        if not self._content_built:
            self.build()
            self._content_built = True
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

    def hide(self):
        """隐藏页面"""
        self.frame.pack_forget()

    def destroy(self):
        """销毁页面"""
        self.frame.destroy()

    # -------- 便捷方法 --------

    def set_status(self, text):
        """更新状态栏文本"""
        if self.on_status_update:
            self.on_status_update(text)

    def create_title(self, parent, text, subtitle=None):
        """创建页面标题区域"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x", pady=(0, 15))

        tk.Label(title_frame, text=text, font=FONT_TITLE,
                 fg=COLORS["primary"], bg=COLORS["bg_content"]).pack(anchor="w")

        if subtitle:
            tk.Label(title_frame, text=subtitle, font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(anchor="w", pady=(5, 0))

        return title_frame

    def create_separator(self, parent):
        """创建水平分隔线"""
        sep = tk.Frame(parent, height=1, bg=COLORS["border_light"])
        sep.pack(fill="x", pady=10)
        return sep

    def create_button(self, parent, text, command=None, style="primary", width=None):
        """创建统一风格按钮"""
        styles = {
            "primary": {"bg": COLORS["primary"], "fg": COLORS["white"],
                         "activebackground": COLORS["primary_dark"], "activeforeground": COLORS["white"]},
            "secondary": {"bg": COLORS["light_gray"], "fg": COLORS["text_main"],
                           "activebackground": COLORS["gray"], "activeforeground": COLORS["white"]},
            "success": {"bg": COLORS["success"], "fg": COLORS["white"],
                         "activebackground": "#1e7e34", "activeforeground": COLORS["white"]},
            "danger": {"bg": COLORS["danger"], "fg": COLORS["white"],
                         "activebackground": "#a71d2a", "activeforeground": COLORS["white"]},
            "warning": {"bg": COLORS["warning"], "fg": COLORS["dark"],
                         "activebackground": "#d39e00", "activeforeground": COLORS["white"]},
            "link": {"bg": COLORS["bg_content"], "fg": COLORS["link"],
                      "activebackground": COLORS["bg_content"], "activeforeground": COLORS["primary"]},
        }
        style_cfg = styles.get(style, styles["primary"])
        btn = tk.Button(parent, text=text, command=command, font=FONT_BODY,
                       relief="flat", cursor="hand2", padx=15, pady=6,
                       borderwidth=0, **style_cfg)
        if width:
            btn.config(width=width)
        return btn
