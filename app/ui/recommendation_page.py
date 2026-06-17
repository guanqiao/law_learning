import tkinter as tk
from tkinter import ttk
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class RecommendationPage(BasePage):
    """智能推荐页面 - 展示个性化学习推荐"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, 
                 on_status_update=None, recommendation_service=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)
        self.recommendation_service = recommendation_service

    def build(self):
        """构建页面内容"""
        main_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        main_container.pack(fill="both", expand=True)

        self.create_title(main_container, "智能推荐", "根据您的学习情况推荐个性化学习内容")

        daily_recommend = self.recommendation_service.generate_daily_recommendation()

        tips_frame = tk.Frame(main_container, bg=COLORS["bg_highlight"])
        tips_frame.pack(fill="x", pady=(0, 15), padx=5)
        
        tk.Label(tips_frame, text="💡 学习建议", font=FONT_HEADING,
                 fg=COLORS["dark"], bg=COLORS["bg_highlight"]).pack(anchor="w", padx=10, pady=(10, 5))
        
        for tip in daily_recommend["learning_tips"]:
            tk.Label(tips_frame, text=f"  • {tip}", font=FONT_BODY,
                     fg=COLORS["text_main"], bg=COLORS["bg_highlight"], justify="left").pack(anchor="w", padx=10)

        self.create_separator(main_container)

        top_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        top_row.pack(fill="x", pady=(0, 15))

        focus_questions_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        focus_questions_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self._build_focus_questions(focus_questions_frame, daily_recommend["practice_questions"])

        kp_review_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        kp_review_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self._build_kp_review(kp_review_frame, daily_recommend["review_knowledge_points"])

        self.create_separator(main_container)

        bottom_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        bottom_row.pack(fill="both", expand=True)

        self._build_personalized_plan(bottom_row)

    def _build_focus_questions(self, parent, questions):
        """构建重点练习题目"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="重点练习题目", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")
        tk.Label(title_frame, text=f"共 {len(questions)} 道推荐题目", font=FONT_SMALL,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(anchor="w")

        container = tk.Frame(parent, bg=COLORS["bg_content"])
        container.pack(fill="both", expand=True)

        columns = ("subject", "question", "reason")
        self.q_tree = ttk.Treeview(container, columns=columns, show="headings", height=8)
        self.q_tree.heading("subject", text="科目")
        self.q_tree.heading("question", text="题目")
        self.q_tree.heading("reason", text="推荐原因")

        self.q_tree.column("subject", width=80, anchor="center")
        self.q_tree.column("question", width=350)
        self.q_tree.column("reason", width=150)

        style = ttk.Style()
        style.configure("Treeview", font=FONT_BODY, rowheight=25)
        style.configure("Treeview.Heading", font=FONT_HEADING)

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.q_tree.yview)
        self.q_tree.configure(yscrollcommand=scrollbar.set)

        self.q_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for q in questions:
            question_text = q.get("question", "")[:50] + "..." if len(q.get("question", "")) > 50 else q.get("question", "")
            self.q_tree.insert("", "end", values=(
                q.get("subject", ""),
                question_text,
                q.get("recommend_reason", "智能推荐")
            ))

        btn = self.create_button(title_frame, "开始练习", 
                                command=self._on_start_practice, style="primary")
        btn.pack(side="right")

    def _build_kp_review(self, parent, kps):
        """构建知识点复习推荐"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="知识点复习推荐", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        self.kp_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        self.kp_frame.pack(fill="both", expand=True)

        if not kps:
            tk.Label(self.kp_frame, text="暂无特别推荐的知识点",
                     font=FONT_BODY, fg=COLORS["text_secondary"], 
                     bg=COLORS["bg_content"]).pack(pady=20)
            return

        for i, kp in enumerate(kps):
            card = tk.Frame(self.kp_frame, bg=COLORS["white"], 
                           relief="solid", borderwidth=1, highlightbackground=COLORS["border_light"],
                           highlightthickness=1)
            card.pack(fill="x", pady=(0, 10), padx=5)

            top_row = tk.Frame(card, bg=COLORS["white"])
            top_row.pack(fill="x", pady=10, padx=10)

            tk.Label(top_row, text=kp["knowledge_point"], font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["white"]).pack(side="left")

            priority_badge = tk.Label(top_row, text=f"优先级: {kp['priority']}", font=FONT_SMALL,
                                      fg=COLORS["white"], bg=COLORS["danger"] if kp["priority"] >= 4 else COLORS["warning"])
            priority_badge.pack(side="right", padx=5)

            info_frame = tk.Frame(card, bg=COLORS["white"])
            info_frame.pack(fill="x", padx=10, pady=(0, 5))
            
            tk.Label(info_frame, text=f"科目: {kp['subject']}", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(side="left", padx=10)
            tk.Label(info_frame, text=f"错题: {kp['wrong_count']}次", font=FONT_SMALL,
                     fg=COLORS["danger"], bg=COLORS["white"]).pack(side="right")

            if kp.get("detail"):
                detail_btn = self.create_button(card, "查看知识点详情", 
                                               command=lambda d=kp["detail"]: self._on_view_kp_detail(d),
                                               style="link", width=15)
                detail_btn.pack(anchor="w", padx=10, pady=(0, 10))

    def _build_personalized_plan(self, parent):
        """构建个性化学习计划建议"""
        title_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="学习计划建议", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        plan = self.recommendation_service.get_personalized_plan()
        status = plan["current_status"]

        status_frame = tk.Frame(parent, bg=COLORS["white"], relief="solid", 
                               borderwidth=1, highlightbackground=COLORS["border_light"],
                               highlightthickness=1)
        status_frame.pack(fill="x", pady=(0, 10))

        tk.Label(status_frame, text=f"总错题数: {status['total_wrong']} | "
                                   f"涉及知识点: {status['knowledge_point_count']} | "
                                   f"平均每题错误: {status['avg_wrong_per_kp']}", 
                 font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["white"]).pack(pady=10, padx=10)

        rec_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        rec_frame.pack(fill="both", expand=True)

        if not plan["recommendations"]:
            tk.Label(rec_frame, text="暂无特别推荐", font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(pady=20)
            return

        for rec in plan["recommendations"]:
            card = tk.Frame(rec_frame, bg=COLORS["white"], 
                           relief="solid", borderwidth=1, highlightbackground=COLORS["border_light"],
                           highlightthickness=1)
            card.pack(fill="x", pady=(0, 10), padx=5)

            icon = self._get_recommendation_icon(rec["type"])
            tk.Label(card, text=f"{icon} {rec['title']}", font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["white"]).pack(anchor="w", pady=(10, 5), padx=10)
            
            tk.Label(card, text=rec["description"], font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(anchor="w", padx=10, pady=(0, 10))

            btn = self.create_button(card, rec["action"], 
                                    command=lambda r=rec: self._on_recommendation_action(r),
                                    style="primary", width=15)
            btn.pack(anchor="w", padx=10, pady=(0, 10))

    def _get_recommendation_icon(self, rec_type):
        """获取推荐类型图标"""
        icons = {
            "review": "📚",
            "focus": "🎯",
            "practice": "✏️",
            "maintain": "✅"
        }
        return icons.get(rec_type, "📋")

    def _on_start_practice(self):
        """开始练习"""
        self.set_status("即将开始推荐题目练习...")
        if self.app_state:
            self.app_state.set_page("practice")

    def _on_view_kp_detail(self, kp_detail):
        """查看知识点详情，跳转到知识点页面"""
        if kp_detail:
            title = kp_detail.get("title", "")
            if self.app_state:
                self.app_state.set_current_knowledge_point(title)
                self.app_state.set_page("notes")
            self.set_status(f"已跳转至知识点: {title}")

    def _on_recommendation_action(self, recommendation):
        """处理推荐操作"""
        action = recommendation["action"]
        if "错题" in action:
            if self.app_state:
                self.app_state.set_page("wrong")
        elif "薄弱" in action:
            if self.app_state:
                self.app_state.set_page("analysis")
        elif "练习" in action:
            if self.app_state:
                self.app_state.set_page("practice")
        self.set_status(f"执行: {action}")