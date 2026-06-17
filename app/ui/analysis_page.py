import tkinter as tk
from tkinter import ttk
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class AnalysisPage(BasePage):
    """错题分析页面 - 展示统计分析和薄弱知识点"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, 
                 on_status_update=None, analysis_service=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)
        self.analysis_service = analysis_service
        self.current_subject = None

    def build(self):
        """构建页面内容"""
        main_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        main_container.pack(fill="both", expand=True)

        self.create_title(main_container, "错题分析", "查看学习薄弱环节和统计分析")

        top_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        top_row.pack(fill="x", pady=(0, 15))

        stats_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        stats_frame.pack(side="left", fill="x", expand=True)
        self._build_summary_stats(stats_frame)

        subject_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        subject_frame.pack(side="right", padx=(20, 0))
        self._build_subject_selector(subject_frame)

        self.create_separator(main_container)

        bottom_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        bottom_row.pack(fill="both", expand=True)

        left_panel = tk.Frame(bottom_row, bg=COLORS["bg_content"])
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self._build_knowledge_point_stats(left_panel)

        right_panel = tk.Frame(bottom_row, bg=COLORS["bg_content"])
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self._build_weak_points(right_panel)

    def _build_summary_stats(self, parent):
        """构建统计摘要"""
        stats = self.analysis_service.analyze_wrong_questions(self.current_subject)
        summary = stats["overall_summary"]
        subject_stats = stats["subject_stats"]

        cards_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        cards_frame.pack(fill="x")

        stat_items = [
            ("总错题数", summary["total_wrong"], COLORS["danger"], "错题"),
            ("涉及科目", summary["subject_count"], COLORS["primary"], "科目"),
            ("涉及章节", summary["chapter_count"], COLORS["info"], "章节"),
            ("知识点数", summary["knowledge_point_count"], COLORS["success"], "知识点"),
        ]

        for label, value, color, unit in stat_items:
            card = tk.Frame(cards_frame, bg=COLORS["white"], relief="solid", 
                           borderwidth=1, highlightbackground=COLORS["border_light"],
                           highlightthickness=1, width=150, height=80)
            card.pack(side="left", padx=10)
            card.pack_propagate(False)

            tk.Label(card, text=str(value), font=("Microsoft YaHei UI", 20, "bold"),
                     fg=color, bg=COLORS["white"]).pack(pady=(10, 0))
            tk.Label(card, text=f"{label} ({unit})", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(pady=(5, 0))

        if subject_stats:
            subject_labels = "\n".join([f"{k}: {v['count']}题" for k, v in subject_stats.items()])
            tk.Label(parent, text="各科目错题分布:", font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w", pady=(15, 5))
            tk.Label(parent, text=subject_labels, font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"], justify="left").pack(anchor="w")

    def _build_subject_selector(self, parent):
        """构建科目选择器"""
        tk.Label(parent, text="选择科目:", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        subjects = ["全部"] + (self.data_manager.get_subjects() if self.data_manager else [])
        self.subject_var = tk.StringVar(value="全部")
        
        for subject in subjects:
            rb = tk.Radiobutton(parent, text=subject, variable=self.subject_var,
                                value=subject, command=self._on_subject_change,
                                font=FONT_BODY, bg=COLORS["bg_content"], fg=COLORS["text_main"],
                                selectcolor=COLORS["bg_content"], activebackground=COLORS["light_gray"])
            rb.pack(anchor="w", pady=2)

    def _build_knowledge_point_stats(self, parent):
        """构建知识点统计"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="知识点错题统计", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        container = tk.Frame(parent, bg=COLORS["bg_content"])
        container.pack(fill="both", expand=True)

        columns = ("kp", "count", "subject")
        self.kp_tree = ttk.Treeview(container, columns=columns, show="headings", height=15)
        self.kp_tree.heading("kp", text="知识点")
        self.kp_tree.heading("count", text="错题数")
        self.kp_tree.heading("subject", text="科目")

        self.kp_tree.column("kp", width=200)
        self.kp_tree.column("count", width=80, anchor="center")
        self.kp_tree.column("subject", width=100, anchor="center")

        style = ttk.Style()
        style.configure("Treeview", font=FONT_BODY, rowheight=25)
        style.configure("Treeview.Heading", font=FONT_HEADING)

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.kp_tree.yview)
        self.kp_tree.configure(yscrollcommand=scrollbar.set)

        self.kp_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._update_kp_stats()

    def _update_kp_stats(self):
        """更新知识点统计"""
        for item in self.kp_tree.get_children():
            self.kp_tree.delete(item)

        analysis = self.analysis_service.analyze_wrong_questions(self.current_subject)
        stats = analysis["knowledge_point_stats"]

        for kp, info in stats.items():
            self.kp_tree.insert("", "end", values=(kp, info["count"], info["subject"]))

    def _build_weak_points(self, parent):
        """构建薄弱知识点列表"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="薄弱知识点", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        self.weak_points_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        self.weak_points_frame.pack(fill="both", expand=True)

        self._update_weak_points()

    def _update_weak_points(self):
        """更新薄弱知识点"""
        for widget in self.weak_points_frame.winfo_children():
            widget.destroy()

        weak_points = self.analysis_service.get_weakest_knowledge_points(limit=5)

        if not weak_points:
            tk.Label(self.weak_points_frame, text="暂无薄弱知识点，继续保持！",
                     font=FONT_BODY, fg=COLORS["text_secondary"], 
                     bg=COLORS["bg_content"]).pack(pady=20)
            return

        for i, wp in enumerate(weak_points):
            card = tk.Frame(self.weak_points_frame, bg=COLORS["white"], 
                           relief="solid", borderwidth=1, highlightbackground=COLORS["border_light"],
                           highlightthickness=1)
            card.pack(fill="x", pady=(0, 10), padx=5)

            top_row = tk.Frame(card, bg=COLORS["white"])
            top_row.pack(fill="x", pady=10, padx=10)

            tk.Label(top_row, text=wp["knowledge_point"], font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["white"]).pack(side="left")
            
            priority_color = COLORS["danger"] if wp["wrong_count"] >= 3 else COLORS["warning"]
            priority_label = tk.Label(top_row, text=f"{wp['wrong_count']}次错误", font=FONT_SMALL,
                                      fg=priority_color, bg=COLORS["white"])
            priority_label.pack(side="right")

            tk.Label(card, text=f"科目: {wp['subject']}", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(anchor="w", padx=10, pady=(0, 10))

            btn = self.create_button(card, "查看相关题目", 
                                    command=lambda kp=wp["knowledge_point"]: self._on_view_kp_questions(kp),
                                    style="secondary", width=15)
            btn.pack(anchor="w", padx=10, pady=(0, 10))

    def _on_subject_change(self):
        """科目选择变化处理"""
        subject = self.subject_var.get()
        self.current_subject = subject if subject != "全部" else None
        self.refresh()

    def _on_view_kp_questions(self, knowledge_point):
        """查看知识点相关题目并跳转到知识点详情"""
        questions = self.analysis_service.get_knowledge_point_wrong(knowledge_point)
        if questions:
            self.set_status(f"知识点 {knowledge_point} 共有 {len(questions)} 道错题")
        else:
            self.set_status(f"知识点 {knowledge_point} 暂无错题")
        
        if self.app_state:
            self.app_state.set_current_knowledge_point(knowledge_point)
            self.app_state.set_page("notes")

    def refresh(self):
        """刷新页面"""
        for widget in self.frame.winfo_children():
            widget.destroy()
        self._content_built = False
        self.build()