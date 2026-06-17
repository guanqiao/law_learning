# -*- coding: utf-8 -*-
"""
主应用框架
=================================
- 顶部标题栏
- 左侧导航栏
- 中间内容区（可切换页面）
- 底部状态栏
"""

import tkinter as tk
from tkinter import ttk
from .theme import COLORS, FONT_TITLE, FONT_BODY, FONT_SMALL, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT


class MainFrame:
    """主应用框架"""

    def __init__(self, root, data_manager, progress_manager, app_state,
                 analysis_service=None, recommendation_service=None,
                 learning_plan_service=None, learning_log_service=None):        
        self.root = root
        self.data_manager = data_manager
        self.progress_manager = progress_manager
        self.app_state = app_state
        self.analysis_service = analysis_service
        self.recommendation_service = recommendation_service
        self.learning_plan_service = learning_plan_service
        self.learning_log_service = learning_log_service

        # 页面字典
        self.pages = {}
        self.current_page = None

        # 配置窗口
        self.root.title("2026法考辅助学习助手")   
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.root.configure(bg=COLORS["bg_main"])

        # 构建界面
        self._build_header()
        self._build_navigation()
        self._build_footer()
        self._build_content_area()

    # -------- 顶部标题栏 --------

    def _build_header(self):
        header = tk.Frame(self.root, bg=COLORS["primary"], height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(header, text="2026法考辅助学习助手",
                        font=FONT_TITLE, fg=COLORS["white"], bg=COLORS["primary"])
        title.pack(side="left", padx=20, pady=14)

        # 右侧显示统计数据
        stats = self.data_manager.get_stats()    
        sub_label = tk.Label(header,
                           text=f"共 {stats['total_questions']} 题 · {stats['total_knowledge_points']} 知识点 · {stats['total_memory_cards']} 卡片",      
                           font=FONT_SMALL, fg=COLORS["light"], bg=COLORS["primary"])
        sub_label.pack(side="right", padx=20, pady=18)

    # -------- 左侧导航栏 --------

    def _build_navigation(self):
        self.nav_frame = tk.Frame(self.root, bg=COLORS["bg_nav"], width=200)    
        self.nav_frame.pack(fill="y", side="left")
        self.nav_frame.pack_propagate(False)

        # 导航标题
        tk.Label(self.nav_frame, text="功能导航", font=FONT_BODY,
                fg=COLORS["text_main"], bg=COLORS["bg_nav"]).pack(pady=(15, 10))

        # 导航按钮配置
        self.nav_items = [
            ("题库练习", "practice"),
            ("知识点笔记", "notes"),
            ("进度管理", "progress"),
            ("背诵模式", "memory"),
            ("模拟考试", "exam"),
            ("错题本练习", "wrong"),
            ("错题分析", "analysis"),
            ("智能推荐", "recommendation"),
            ("学习计划", "plan"),
            ("学习报告", "report"),
        ]

        self.nav_buttons = {}
        for text, page_key in self.nav_items:
            btn = tk.Button(self.nav_frame, text=text, font=FONT_BODY,
                           bg=COLORS["bg_nav"], fg=COLORS["text_main"],
                           relief="flat", cursor="hand2", anchor="w",
                           padx=20, pady=12,
                           command=lambda pk=page_key: self.show_page(pk))      
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[page_key] = btn

        # 统计信息
        self._update_nav_stats()

    def _update_nav_stats(self):
        # 清除旧的统计区域
        for widget in self.nav_frame.winfo_children():
            if hasattr(widget, "_is_stats_area"):
                widget.destroy()

        stats_frame = tk.Frame(self.nav_frame, bg=COLORS["bg_nav"])
        stats_frame._is_stats_area = True
        stats_frame.pack(side="bottom", pady=15, padx=15, fill="x")

        tk.Label(stats_frame, text="我的学习", font=FONT_BODY,
                fg=COLORS["text_main"], bg=COLORS["bg_nav"], anchor="w").pack(anchor="w", pady=(0, 8))

        total_done = self.progress_manager.get_overall_progress()["total_completed"]
        wrong_count = self.progress_manager.get_wrong_count()
        fav_count = self.progress_manager.get_favorite_count()
        note_count = self.progress_manager.get_note_count()

        stats_text = (
            f"已答题 {total_done}\n"
            f"错题: {wrong_count}\n"
            f"收藏: {fav_count}\n"
            f"笔记: {note_count}"
        )
        tk.Label(stats_frame, text=stats_text, font=FONT_SMALL,
                fg=COLORS["text_secondary"], bg=COLORS["bg_nav"],
                justify="left", anchor="w").pack(anchor="w")

    # -------- 内容区 --------

    def _build_content_area(self):
        self.content_frame = tk.Frame(self.root, bg=COLORS["bg_content"])       
        self.content_frame.pack(fill="both", expand=True, side="left")

    def register_page(self, page_key, page_instance):
        """注册页面"""
        self.pages[page_key] = page_instance

    def show_page(self, page_key):
        """切换到指定页面"""
        # 隐藏当前页面
        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].hide()

        # 显示新页面
        if page_key in self.pages:
            self.pages[page_key].show()
            self.current_page = page_key
            self.app_state.set_page(page_key)

            # 高亮导航
            for key, btn in self.nav_buttons.items():
                if key == page_key:
                    btn.config(bg=COLORS["primary"], fg=COLORS["white"])        
                else:
                    btn.config(bg=COLORS["bg_nav"], fg=COLORS["text_main"])     

            # 更新统计
            self._update_nav_stats()

    def refresh_current(self):
        """刷新当前页面"""
        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].refresh()
        self._update_nav_stats()

    # -------- 底部状态栏 --------

    def _build_footer(self):
        self.footer = tk.Frame(self.root, bg=COLORS["light_gray"], height=32)   
        self.footer.pack(fill="x", side="bottom")
        self.footer.pack_propagate(False)

        self.status_label = tk.Label(self.footer, text="准备就绪",
                                    font=FONT_SMALL, fg=COLORS["text_main"],    
                                    bg=COLORS["light_gray"])
        self.status_label.pack(side="left", padx=15, pady=8)

    def set_status(self, text):
        """更新状态栏文本"""
        self.status_label.config(text=text)
        self.root.update_idletasks()

    def get_content_frame(self):
        """获取内容区容器"""
        return self.content_frame