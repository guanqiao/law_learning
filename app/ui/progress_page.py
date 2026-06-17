# 学习进度管理页面
"""
ProgressPage: 展示用户学习进度、答题统计、各科目进度详情
- 总体统计卡: 答题数 / 正确数 / 正确率 / 错题 / 收藏 / 笔记
- 各科目进度: 进度条 + 正确率 + 错题数 + 详细文本
"""

import tkinter as tk
from tkinter import ttk, messagebox
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY


class ProgressPage(BasePage):
    """学习进度页面"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, on_status_update=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

    def build(self):
        """构建页面内容"""
        self.create_title(self.frame, "学习进度", subtitle="查看您的学习情况与各科目进展")

        self._build_overall_stats()
        self._build_subject_progress()
        self._build_action_buttons()

        self.set_status("学习进度页面已加载")

    def refresh(self):
        """刷新数据"""
        self._update_overall_stats()
        self._update_subject_progress()
        self.set_status("进度数据已刷新")

    # -------- 总体统计卡 --------

    def _build_overall_stats(self):
        """构建总体统计卡区域"""
        stats_frame = tk.LabelFrame(
            self.frame,
            text=" 总体统计 ",
            font=FONT_HEADING,
            fg=COLORS["primary"],
            bg=COLORS["bg_content"],
            bd=1,
            relief="solid",
            labelanchor="nw",
            padx=15,
            pady=10,
        )
        stats_frame.pack(fill="x", pady=(5, 15))

        self.overall_container = tk.Frame(stats_frame, bg=COLORS["bg_content"])
        self.overall_container.pack(fill="x")

        self.overall_labels = {}
        labels = [
            ("total_completed", "总答题数", COLORS["primary"]),
            ("total_correct", "总正确数", COLORS["success"]),
            ("accuracy", "正确率", COLORS["info"]),
            ("wrong_count", "错题数", COLORS["wrong"]),
            ("favorite_count", "收藏数", COLORS["warning"]),
            ("note_count", "笔记数", COLORS["dark"]),
        ]

        for i, (key, title, color) in enumerate(labels):
            card = tk.Frame(self.overall_container, bg=COLORS["bg_card"], bd=1, relief="solid",
                            highlightbackground=COLORS["border_light"], highlightthickness=1)
            card.grid(row=0, column=i, padx=8, pady=5, sticky="nsew")
            self.overall_container.grid_columnconfigure(i, weight=1)

            tk.Label(card, text=title, font=FONT_BODY, fg=COLORS["text_secondary"],
                     bg=COLORS["bg_card"]).pack(padx=15, pady=(8, 2))

            value_label = tk.Label(card, text="0", font=FONT_TITLE, fg=color, bg=COLORS["bg_card"])
            value_label.pack(padx=15, pady=(2, 8))
            self.overall_labels[key] = value_label

        self._update_overall_stats()

    def _update_overall_stats(self):
        """更新总体统计数据"""
        overall = self.progress_manager.get_overall_progress()
        wrong_count = self.progress_manager.get_wrong_count()
        favorite_count = self.progress_manager.get_favorite_count()
        note_count = self.progress_manager.get_note_count()

        self.overall_labels["total_completed"].config(text=str(overall["total_completed"]))
        self.overall_labels["total_correct"].config(text=str(overall["total_correct"]))
        self.overall_labels["accuracy"].config(text=f"{overall['accuracy']:.1f}%")
        self.overall_labels["wrong_count"].config(text=str(wrong_count))
        self.overall_labels["favorite_count"].config(text=str(favorite_count))
        self.overall_labels["note_count"].config(text=str(note_count))

    # -------- 各科目进度 --------

    def _build_subject_progress(self):
        """构建各科目进度区域"""
        section_frame = tk.LabelFrame(
            self.frame,
            text=" 各科目进度 ",
            font=FONT_HEADING,
            fg=COLORS["primary"],
            bg=COLORS["bg_content"],
            bd=1,
            relief="solid",
            labelanchor="nw",
            padx=15,
            pady=10,
        )
        section_frame.pack(fill="x", pady=(5, 10))

        self.subjects_container = tk.Frame(section_frame, bg=COLORS["bg_content"])
        self.subjects_container.pack(fill="x")

        self.subject_widgets = []
        self._update_subject_progress()

    def _update_subject_progress(self):
        """更新各科目进度内容"""
        for w in self.subjects_container.winfo_children():
            w.destroy()
        self.subject_widgets = []

        subjects = self.data_manager.get_subjects()

        for idx, subject in enumerate(subjects):
            subject_card = tk.Frame(self.subjects_container, bg=COLORS["bg_card"], bd=1, relief="solid",
                                    highlightbackground=COLORS["border_light"], highlightthickness=1)
            subject_card.pack(fill="x", pady=6)

            header = tk.Frame(subject_card, bg=COLORS["bg_card"])
            header.pack(fill="x", padx=12, pady=(10, 5))

            tk.Label(header, text=subject, font=FONT_HEADING, fg=COLORS["primary"],
                     bg=COLORS["bg_card"]).pack(side="left")

            progress_info = self.progress_manager.get_subject_progress(subject)
            total_questions = len(self.data_manager.get_questions(subject))
            completed = progress_info.get("completed", 0)
            correct = progress_info.get("correct", 0)
            wrong_count = self.progress_manager.get_wrong_count(subject)

            if total_questions > 0:
                progress_pct = (completed / total_questions) * 100
            else:
                progress_pct = 0
            if completed > 0:
                accuracy = (correct / completed) * 100
            else:
                accuracy = 0.0

            info_text = f"已答 {completed} / {total_questions} 题  |  正确率 {accuracy:.1f}%  |  错题 {wrong_count} 道"
            tk.Label(header, text=info_text, font=FONT_BODY, fg=COLORS["text_secondary"],
                     bg=COLORS["bg_card"]).pack(side="right")

            bar_wrap = tk.Frame(subject_card, bg=COLORS["bg_card"])
            bar_wrap.pack(fill="x", padx=12, pady=(0, 5))

            progress_bar = ttk.Progressbar(
                bar_wrap,
                orient="horizontal",
                length=400,
                mode="determinate",
                maximum=100,
            )
            progress_bar["value"] = progress_pct
            progress_bar.pack(side="left", fill="x", expand=True)

            tk.Label(bar_wrap, text=f"{progress_pct:.1f}%", font=FONT_BODY, fg=COLORS["primary"],
                     bg=COLORS["bg_card"], width=8, anchor="e").pack(side="right", padx=(10, 0))

            detail = (f"总题数: {total_questions}  |  已答: {completed}  |  "
                      f"正确: {correct}  |  错误: {completed - correct}  |  错题本: {wrong_count}")
            tk.Label(subject_card, text=detail, font=FONT_BODY, fg=COLORS["text_main"],
                     bg=COLORS["bg_card"]).pack(anchor="w", padx=12, pady=(0, 10))

            self.subject_widgets.append((progress_bar, subject))

    # -------- 操作按钮 --------

    def _build_action_buttons(self):
        """构建操作按钮区域"""
        btn_frame = tk.Frame(self.frame, bg=COLORS["bg_content"])
        btn_frame.pack(fill="x", pady=(10, 0))

        refresh_btn = self.create_button(btn_frame, "刷新数据", command=self.refresh, style="primary")
        refresh_btn.pack(side="left", padx=(0, 10))

        reset_btn = self.create_button(btn_frame, "重置数据", command=self._on_reset_click, style="danger")
        reset_btn.pack(side="left")

    def _on_reset_click(self):
        """点击重置数据按钮"""
        confirm = messagebox.askyesno(
            "确认重置",
            "确定要清空所有学习数据吗？\n此操作将删除：答题进度、错题、收藏、笔记，且不可恢复。",
            parent=self.frame,
        )
        if confirm:
            self.progress_manager.reset_all()
            self.refresh()
            self.set_status("所有学习数据已重置")
