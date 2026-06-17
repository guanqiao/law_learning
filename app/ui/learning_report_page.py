import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class LearningReportPage(BasePage):
    """学习报告页面 - 展示学习统计和趋势分析"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, 
                 on_status_update=None, learning_log_service=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)
        self.learning_log_service = learning_log_service

    def build(self):
        """构建页面内容"""
        main_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        main_container.pack(fill="both", expand=True)

        self.create_title(main_container, "学习报告", "查看学习统计和趋势分析")

        summary_frame = tk.Frame(main_container, bg=COLORS["bg_highlight"])
        summary_frame.pack(fill="x", pady=(0, 15), padx=5)

        stats = self.learning_log_service.get_summary_statistics()
        
        summary_labels = [
            ("📚 总学习时长", f"{stats['total_study_time']}分钟"),
            ("✅ 答对题目", str(stats['total_correct'])),
            ("❌ 答错题目", str(stats['total_wrong'])),
            ("📊 正确率", f"{stats['accuracy_rate']}%"),
            ("🎯 学习天数", str(stats['study_days'])),
            ("🔥 连续学习", f"{stats['streak_days']}天")
        ]

        for label_text, value_text in summary_labels:
            label = tk.Label(summary_frame, text=f"{label_text}: {value_text}", 
                            font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["bg_highlight"])
            label.pack(side="left", padx=20, pady=10)

        self.create_separator(main_container)

        top_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        top_row.pack(fill="x", pady=(0, 15))

        trend_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        trend_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self._build_trend_chart(trend_frame)

        subject_frame = tk.Frame(top_row, bg=COLORS["bg_content"])
        subject_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self._build_subject_stats(subject_frame)

        self.create_separator(main_container)

        bottom_frame = tk.Frame(main_container, bg=COLORS["bg_content"])
        bottom_frame.pack(fill="both", expand=True)
        self._build_recent_sessions(bottom_frame)

    def _build_trend_chart(self, parent):
        """构建学习趋势图表"""
        tk.Label(parent, text="学习趋势（近7天）", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        trends = self.learning_log_service.get_weekly_trend()
        
        chart_frame = tk.Frame(parent, bg=COLORS["white"], relief="solid", 
                              borderwidth=1, highlightbackground=COLORS["border_light"],
                              highlightthickness=1)
        chart_frame.pack(fill="both", expand=True, pady=(0, 10))

        max_time = max(trends.values(), default=1)
        
        canvas = tk.Canvas(chart_frame, bg=COLORS["white"], height=150)
        canvas.pack(fill="both", expand=True, pady=10)

        width = 600
        height = 150
        padding = 40

        canvas.create_line(padding, height - padding, width - padding, height - padding, 
                          fill=COLORS["border_light"])

        bars = []
        x = padding + 20
        bar_width = 50
        gap = 30

        for date, study_time in trends.items():
            bar_height = (study_time / max_time) * (height - 2 * padding) if max_time > 0 else 0
            y = height - padding - bar_height
            
            canvas.create_rectangle(x, y, x + bar_width, height - padding, 
                                   fill=COLORS["primary"], outline="")
            
            canvas.create_text(x + bar_width / 2, height - padding + 20, 
                              text=date[-2:], font=FONT_SMALL, fill=COLORS["text_secondary"])
            
            if study_time > 0:
                canvas.create_text(x + bar_width / 2, y - 10, 
                                  text=f"{study_time}分钟", font=FONT_SMALL, 
                                  fill=COLORS["text_main"])
            
            bars.append((date, study_time))
            x += bar_width + gap

    def _build_subject_stats(self, parent):
        """构建科目统计"""
        tk.Label(parent, text="科目统计", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        stats = self.learning_log_service.get_subject_statistics()
        
        container = tk.Frame(parent, bg=COLORS["white"], relief="solid", 
                            borderwidth=1, highlightbackground=COLORS["border_light"],
                            highlightthickness=1)
        container.pack(fill="both", expand=True)

        columns = ("subject", "correct", "wrong", "accuracy")
        tree = ttk.Treeview(container, columns=columns, show="headings", height=5)
        tree.heading("subject", text="科目")
        tree.heading("correct", text="答对")
        tree.heading("wrong", text="答错")
        tree.heading("accuracy", text="正确率")

        tree.column("subject", width=100)
        tree.column("correct", width=60, anchor="center")
        tree.column("wrong", width=60, anchor="center")
        tree.column("accuracy", width=80, anchor="center")

        style = ttk.Style()
        style.configure("Treeview", font=FONT_BODY, rowheight=25)

        for subject, info in stats.items():
            tree.insert("", "end", values=(
                subject,
                info["correct"],
                info["wrong"],
                f"{info['accuracy']}%"
            ))

        tree.pack(fill="both", expand=True)

    def _build_recent_sessions(self, parent):
        """构建最近学习会话"""
        tk.Label(parent, text="最近学习记录", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(anchor="w")

        sessions = self.learning_log_service.get_recent_sessions(10)
        
        container = tk.Frame(parent, bg=COLORS["bg_content"])
        container.pack(fill="both", expand=True)

        if not sessions:
            tk.Label(container, text="暂无学习记录", font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(pady=20)
            return

        for session in sessions:
            card = tk.Frame(container, bg=COLORS["white"], relief="solid", 
                           borderwidth=1, highlightbackground=COLORS["border_light"],
                           highlightthickness=1)
            card.pack(fill="x", pady=(0, 10), padx=5)

            top_row = tk.Frame(card, bg=COLORS["white"])
            top_row.pack(fill="x", pady=10, padx=10)

            tk.Label(top_row, text=session["type"], font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["white"]).pack(side="left")
            
            if session.get("subject"):
                tk.Label(top_row, text=session["subject"], font=FONT_SMALL,
                         fg=COLORS["primary"], bg=COLORS["white"]).pack(side="left", padx=10)

            tk.Label(top_row, text=session["start_time"], font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(side="right")

            info_frame = tk.Frame(card, bg=COLORS["white"])
            info_frame.pack(fill="x", padx=10, pady=(0, 10))

            tk.Label(info_frame, text=f"时长: {session['duration']}分钟", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(side="left")
            
            if session.get("questions_answered"):
                tk.Label(info_frame, text=f"答题: {session['questions_answered']}题", font=FONT_SMALL,
                         fg=COLORS["text_secondary"], bg=COLORS["white"]).pack(side="left", padx=10)
            
            if session.get("correct_count") and session.get("wrong_count"):
                tk.Label(info_frame, text=f"正确: {session['correct_count']}", font=FONT_SMALL,
                         fg=COLORS["success"], bg=COLORS["white"]).pack(side="right")
                tk.Label(info_frame, text=f"错误: {session['wrong_count']}", font=FONT_SMALL,
                         fg=COLORS["danger"], bg=COLORS["white"]).pack(side="right", padx=10)