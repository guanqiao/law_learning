# 模拟考试页面
"""
ExamPage: 模拟考试三阶段流程
- 阶段1: 考试设置（选择科目、题数、时长）
- 阶段2: 答题页（显示题目、倒计时、翻页、交卷）
- 阶段3: 成绩报告（统计、错题回顾、记录成绩）
"""

import tkinter as tk
from tkinter import messagebox, ttk
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class ExamPage(BasePage):
    """模拟考试页面"""

    ALL_SUBJECTS_KEY = "__ALL__"
    TIME_UNLIMITED_KEY = 0

    def __init__(self, parent, data_manager, progress_manager, app_state, on_status_update):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

        # 阶段状态: "setup" | "exam" | "report"
        self.phase = "setup"

        # 设置相关
        self.subject_var = None
        self.count_var = None
        self.time_var = None

        # 考试相关
        self.exam_questions = []
        self.exam_answers = {}  # {question_index: selected_letter}
        self.exam_subject = None
        self.exam_count = 0
        self.exam_time_limit = 0  # 分钟, 0表示不限
        self.current_index = 0
        self.remaining_seconds = 0
        self.total_seconds = 0
        self.timer_running = False
        self.timer_job = None

        # 主容器区（会在不同阶段重绘）
        self.main_container = None

    # ===========================================================
    # 基础构建
    # ===========================================================

    def build(self):
        """构建页面入口"""
        self.create_title(self.frame, "模拟考试", "选择科目、题数和时长，开始一场模拟考试")
        self.main_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        self.main_container.pack(fill="both", expand=True)
        self._show_setup()

    def refresh(self):
        """刷新页面（从外部切换进来时调用）"""
        if self.phase == "exam":
            # 刷新不重绘答题页，以免打断用户
            return
        self._redraw()

    # ===========================================================
    # 阶段切换 - 清除主容器并重绘
    # ===========================================================

    def _redraw(self):
        for w in self.main_container.winfo_children():
            w.destroy()
        if self.phase == "setup":
            self._show_setup()
        elif self.phase == "exam":
            self._show_exam()
        elif self.phase == "report":
            self._show_report()

    def _stop_timer(self):
        if self.timer_job is not None:
            try:
                self.parent.after_cancel(self.timer_job)
            except Exception:
                pass
            self.timer_job = None
        self.timer_running = False

    # ===========================================================
    # 阶段1: 考试设置页
    # ===========================================================

    def _show_setup(self):
        """绘制考试设置页"""
        self.phase = "setup"

        card = tk.Frame(self.main_container, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border_light"], highlightthickness=1)
        card.pack(fill="x", padx=10, pady=10)

        tk.Label(card, text="考试设置", font=FONT_HEADING,
                 fg=COLORS["primary"], bg=COLORS["bg_card"]).pack(anchor="w", padx=20, pady=(15, 5))

        self._build_separator_label(card, "科目选择")

        subject_frame = tk.Frame(card, bg=COLORS["bg_card"])
        subject_frame.pack(fill="x", padx=20, pady=(5, 10))

        self.subject_var = tk.StringVar()
        self.subject_var.set(self.ALL_SUBJECTS_KEY)

        # 全部混合
        self._build_radio(subject_frame, "全部混合", self.ALL_SUBJECTS_KEY, self.subject_var)

        # 各科目
        for subj in self.data_manager.get_subjects():
            self._build_radio(subject_frame, subj, subj, self.subject_var)

        self._build_separator_label(card, "题目数量")

        count_frame = tk.Frame(card, bg=COLORS["bg_card"])
        count_frame.pack(fill="x", padx=20, pady=(5, 10))

        tk.Label(count_frame, text="选择题数: ", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(side="left")

        self.count_var = tk.StringVar()
        count_values = ["10", "20", "30", "50", "100"]
        self.count_var.set("20")

        count_combo = ttk.Combobox(count_frame, values=count_values, textvariable=self.count_var,
                                   state="readonly", width=10, font=FONT_BODY)
        count_combo.pack(side="left")

        self._build_separator_label(card, "考试时长")

        time_frame = tk.Frame(card, bg=COLORS["bg_card"])
        time_frame.pack(fill="x", padx=20, pady=(5, 10))

        tk.Label(time_frame, text="选择时长: ", font=FONT_BODY,
                 bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(side="left")

        self.time_var = tk.StringVar()
        time_values = ["不限时", "15分钟", "30分钟", "45分钟", "60分钟"]
        self.time_var.set("不限时")

        time_combo = ttk.Combobox(time_frame, values=time_values, textvariable=self.time_var,
                                  state="readonly", width=12, font=FONT_BODY)
        time_combo.pack(side="left")

        # 开始按钮
        btn_frame = tk.Frame(card, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", padx=20, pady=20)

        start_btn = self.create_button(btn_frame, "开始考试", command=self._start_exam, style="primary")
        start_btn.pack(side="right")

        # 历史记录
        self._show_history()

    def _build_separator_label(self, parent, text):
        frame = tk.Frame(parent, bg=COLORS["bg_card"])
        frame.pack(fill="x", padx=20, pady=(10, 0))
        tk.Label(frame, text=text, font=FONT_BODY,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack(anchor="w")

    def _build_radio(self, parent, text, value, variable):
        rb = tk.Radiobutton(parent, text=text, variable=variable, value=value,
                            font=FONT_BODY, bg=COLORS["bg_card"], fg=COLORS["text_main"],
                            selectcolor=COLORS["bg_card"], activebackground=COLORS["bg_card"],
                            cursor="hand2")
        rb.pack(side="left", padx=8, pady=2)

    def _show_history(self):
        """显示最近考试历史"""
        history = self.progress_manager.get_exam_history()
        if not history:
            return

        card = tk.Frame(self.main_container, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border_light"], highlightthickness=1)
        card.pack(fill="x", padx=10, pady=10)

        tk.Label(card, text="最近考试记录", font=FONT_HEADING,
                 fg=COLORS["primary"], bg=COLORS["bg_card"]).pack(anchor="w", padx=20, pady=(15, 10))

        header = tk.Frame(card, bg=COLORS["light"])
        header.pack(fill="x", padx=20)
        for htext, w in [("时间", 20), ("科目", 12), ("题数", 8), ("正确", 8), ("得分(%)", 10), ("用时", 10)]:
            tk.Label(header, text=htext, font=(FONT_BODY[0], FONT_BODY[1], "bold"),
                     fg=COLORS["text_main"], bg=COLORS["light"],
                     width=w, anchor="w").pack(side="left", padx=5, pady=6)

        recent = history[-8:][::-1]
        for item in recent:
            row = tk.Frame(card, bg=COLORS["bg_card"])
            row.pack(fill="x", padx=20)
            total_time = item.get("total_time", 0)
            mm = total_time // 60
            ss = total_time % 60
            time_str = f"{mm:02d}:{ss:02d}"
            subject = item.get("subject", "-")
            qc = item.get("question_count", 0)
            cc = item.get("correct_count", 0)
            score = f"{item.get('score', 0):.1f}"
            ts = item.get("timestamp", "-")
            for val, w in [(ts, 20), (subject, 12), (str(qc), 8), (str(cc), 8), (score, 10), (time_str, 10)]:
                tk.Label(row, text=val, font=FONT_BODY,
                         fg=COLORS["text_main"], bg=COLORS["bg_card"],
                         width=w, anchor="w").pack(side="left", padx=5, pady=4)

        tk.Frame(card, bg=COLORS["bg_card"]).pack(pady=5)

    # ===========================================================
    # 开始考试
    # ===========================================================

    def _start_exam(self):
        subject_key = self.subject_var.get()
        try:
            count = int(self.count_var.get())
        except (ValueError, TypeError):
            count = 20

        time_text = self.time_var.get()
        if time_text == "不限时":
            time_limit = 0
        else:
            try:
                time_limit = int(time_text.replace("分钟", ""))
            except (ValueError, TypeError):
                time_limit = 0

        # 获取题目
        if subject_key == self.ALL_SUBJECTS_KEY:
            fetch_subject = None
            display_subject = "全部混合"
        else:
            fetch_subject = subject_key
            display_subject = subject_key

        questions = self.data_manager.get_random_questions(fetch_subject, count)
        if not questions:
            messagebox.showinfo("提示", "题库中没有可用的题目")
            return

        self.exam_questions = questions
        self.exam_count = len(questions)
        self.exam_subject = display_subject
        self.exam_time_limit = time_limit
        self.exam_answers = {}
        self.current_index = 0

        if time_limit > 0:
            self.total_seconds = time_limit * 60
            self.remaining_seconds = self.total_seconds
        else:
            self.total_seconds = 0
            self.remaining_seconds = 0

        self.phase = "exam"
        self._redraw()

        if time_limit > 0:
            self._start_timer()

        self.set_status(f"考试开始 - {display_subject} 共 {self.exam_count} 题")

    # ===========================================================
    # 阶段2: 答题页
    # ===========================================================

    def _show_exam(self):
        for w in self.main_container.winfo_children():
            w.destroy()

        # 顶部状态栏：倒计时 + 进度
        top_bar = tk.Frame(self.main_container, bg=COLORS["primary"])
        top_bar.pack(fill="x")

        self.progress_label = tk.Label(top_bar, text="", font=FONT_BODY,
                                       fg=COLORS["white"], bg=COLORS["primary"])
        self.progress_label.pack(side="left", padx=20, pady=10)

        self.timer_label = tk.Label(top_bar, text="", font=FONT_HEADING,
                                    fg=COLORS["white"], bg=COLORS["primary"])
        self.timer_label.pack(side="right", padx=20, pady=8)

        # 题目滚动容器
        self.question_scroll_frame = tk.Frame(self.main_container, bg=COLORS["bg_content"])
        self.question_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._render_exam_question()

        # 底部按钮栏
        bottom_bar = tk.Frame(self.main_container, bg=COLORS["bg_card"],
                              highlightbackground=COLORS["border_light"], highlightthickness=1)
        bottom_bar.pack(fill="x", padx=10, pady=(0, 10))

        prev_btn = self.create_button(bottom_bar, "上一题", command=self._exam_prev, style="secondary")
        prev_btn.pack(side="left", padx=10, pady=10)

        next_text = "下一题" if self.current_index < self.exam_count - 1 else "交卷"
        next_btn = self.create_button(bottom_bar, next_text, command=self._exam_next_or_submit, style="primary")
        next_btn.pack(side="left", padx=5, pady=10)

        submit_btn = self.create_button(bottom_bar, "立即交卷", command=self._confirm_submit, style="success")
        submit_btn.pack(side="right", padx=10, pady=10)

        # 题号导航
        nav_frame = tk.Frame(bottom_bar, bg=COLORS["bg_card"])
        nav_frame.pack(side="right", padx=20, pady=10)
        tk.Label(nav_frame, text="题号: ", font=FONT_SMALL,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack(side="left")
        for i in range(self.exam_count):
            color = COLORS["success"] if i in self.exam_answers else COLORS["light_gray"]
            fg = COLORS["white"] if i in self.exam_answers else COLORS["text_main"]
            if i == self.current_index:
                color = COLORS["primary"]
                fg = COLORS["white"]
            btn = tk.Button(nav_frame, text=str(i + 1), font=FONT_SMALL,
                            bg=color, fg=fg, width=2, relief="flat",
                            cursor="hand2", command=lambda idx=i: self._exam_jump(idx))
            btn.pack(side="left", padx=2)

        self._update_top_labels()

    def _render_exam_question(self):
        for w in self.question_scroll_frame.winfo_children():
            w.destroy()

        if not self.exam_questions or self.current_index >= len(self.exam_questions):
            return

        q = self.exam_questions[self.current_index]

        card = tk.Frame(self.question_scroll_frame, bg=COLORS["bg_card"],
                        highlightbackground=COLORS["border_light"], highlightthickness=1)
        card.pack(fill="both", expand=True, padx=5, pady=5)

        # 信息栏
        info_frame = tk.Frame(card, bg=COLORS["light"])
        info_frame.pack(fill="x")

        subject = q.get("subject", self.exam_subject)
        chapter = q.get("chapter", "")
        info_text = f"科目: {subject}"
        if chapter:
            info_text += f" | 章节: {chapter}"
        info_text += f" | 题型: {q.get('type', '单选')}"

        tk.Label(info_frame, text=info_text, font=FONT_SMALL,
                 fg=COLORS["text_secondary"], bg=COLORS["light"]).pack(side="left", padx=10, pady=8)

        # 题目
        tk.Label(card, text=f"第 {self.current_index + 1} 题",
                 font=FONT_HEADING, fg=COLORS["primary"], bg=COLORS["bg_card"]).pack(anchor="w", padx=15, pady=(10, 5))

        q_text = q.get("question", "")
        tk.Label(card, text=q_text, font=FONT_BODY,
                 fg=COLORS["text_main"], bg=COLORS["bg_card"],
                 wraplength=900, justify="left").pack(anchor="w", padx=15, pady=(0, 15))

        # 选项
        options = q.get("options", [])
        current_answer = self.exam_answers.get(self.current_index)

        self.option_vars = {}
        for opt in options:
            opt_letter = opt.strip()[0] if opt.strip() else ""
            var = tk.StringVar()
            if current_answer == opt_letter:
                var.set(opt_letter)
            else:
                var.set("")
            self.option_vars[opt_letter] = var

            fg = COLORS["text_main"]
            if current_answer == opt_letter:
                fg = COLORS["primary"]
                font = (FONT_BODY[0], FONT_BODY[1], "bold")
            else:
                font = FONT_BODY

            rb = tk.Radiobutton(card, text=opt, variable=var, value=opt_letter,
                                font=font, fg=fg, bg=COLORS["bg_card"],
                                anchor="w", padx=15, pady=8, cursor="hand2",
                                selectcolor=COLORS["bg_card"], activebackground=COLORS["bg_card"],
                                command=lambda l=opt_letter: self._exam_select(l))
            rb.pack(fill="x", padx=10, pady=2)

    def _exam_select(self, letter):
        """选择选项后自动记录"""
        self.exam_answers[self.current_index] = letter
        self._update_top_labels()
        # 自动跳转下一题（若还有）
        if self.current_index < self.exam_count - 1:
            self.current_index += 1
            self._redraw()
        else:
            # 最后一题，重绘以更新导航
            self._redraw()

    def _exam_prev(self):
        if self.current_index > 0:
            self.current_index -= 1
            self._redraw()

    def _exam_next_or_submit(self):
        if self.current_index < self.exam_count - 1:
            self.current_index += 1
            self._redraw()
        else:
            self._confirm_submit()

    def _exam_jump(self, idx):
        self.current_index = idx
        self._redraw()

    def _confirm_submit(self):
        answered = len(self.exam_answers)
        unanswered = self.exam_count - answered
        if unanswered > 0:
            if not messagebox.askyesno("确认交卷",
                                       f"还有 {unanswered} 题未作答，确定交卷吗？"):
                return
        self._submit_exam(reason="manual")

    # ===========================================================
    # 倒计时
    # ===========================================================

    def _start_timer(self):
        self.timer_running = True
        self._tick()

    def _tick(self):
        if not self.timer_running:
            return
        if self.phase != "exam":
            self.timer_running = False
            return

        self._update_top_labels()

        if self.remaining_seconds <= 0:
            self.timer_running = False
            messagebox.showinfo("时间到", "考试时间已结束，系统将自动交卷")
            self._submit_exam(reason="timeout")
            return

        self.remaining_seconds -= 1
        self.timer_job = self.parent.after(1000, self._tick)

    def _update_top_labels(self):
        if hasattr(self, "progress_label") and hasattr(self, "timer_label"):
            self.progress_label.config(text=f"{self.exam_subject} · 第 {self.current_index + 1}/{self.exam_count} 题 · 已答 {len(self.exam_answers)} 题")
            if self.exam_time_limit > 0:
                mm = self.remaining_seconds // 60
                ss = self.remaining_seconds % 60
                time_text = f"⏱ {mm:02d}:{ss:02d}"
                color = COLORS["danger"] if self.remaining_seconds < 60 else COLORS["white"]
                self.timer_label.config(text=time_text, fg=color)
            else:
                self.timer_label.config(text="不限时")

    # ===========================================================
    # 交卷
    # ===========================================================

    def _submit_exam(self, reason="manual"):
        self._stop_timer()
        # 计算成绩
        correct = 0
        wrong_list = []  # 错题列表
        for idx, q in enumerate(self.exam_questions):
            selected = self.exam_answers.get(idx)
            correct_answer = q.get("answer", "")
            is_correct = selected is not None and (selected == correct_answer or selected in correct_answer)
            if is_correct:
                correct += 1
            else:
                wrong_list.append({
                    "index": idx,
                    "question": q,
                    "selected": selected,
                    "correct": correct_answer,
                })

        total = self.exam_count
        answered = len(self.exam_answers)
        score = (correct / total * 100) if total > 0 else 0.0

        if self.exam_time_limit > 0:
            used_seconds = self.total_seconds - self.remaining_seconds
        else:
            used_seconds = 0

        # 缓存结果
        self.last_result = {
            "total": total,
            "answered": answered,
            "correct": correct,
            "wrong": total - correct,
            "score": score,
            "wrong_list": wrong_list,
            "used_seconds": used_seconds,
            "subject": self.exam_subject,
        }

        # 记录成绩
        exam_info = {
            "subject": self.exam_subject,
            "question_count": total,
            "correct_count": correct,
            "total_time": used_seconds,
            "score": score,
        }
        self.progress_manager.record_exam(exam_info)

        self.phase = "report"
        self._redraw()
        self.set_status(f"考试结束 - 得分 {score:.1f}%")

    # ===========================================================
    # 阶段3: 成绩报告页
    # ===========================================================

    def _show_report(self):
        for w in self.main_container.winfo_children():
            w.destroy()

        result = getattr(self, "last_result", None)
        if result is None:
            tk.Label(self.main_container, text="没有考试记录", font=FONT_TITLE,
                     fg=COLORS["primary"], bg=COLORS["bg_content"]).pack(pady=30)
            return

        # 成绩总览卡片
        overview = tk.Frame(self.main_container, bg=COLORS["bg_card"],
                            highlightbackground=COLORS["border_light"], highlightthickness=1)
        overview.pack(fill="x", padx=10, pady=10)

        tk.Label(overview, text="考试结束！", font=FONT_TITLE,
                 fg=COLORS["primary"], bg=COLORS["bg_card"]).pack(anchor="w", padx=20, pady=(15, 5))
        tk.Label(overview, text=f"科目: {result['subject']}", font=FONT_BODY,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack(anchor="w", padx=20)

        stats_frame = tk.Frame(overview, bg=COLORS["bg_card"])
        stats_frame.pack(fill="x", padx=20, pady=20)

        score_color = COLORS["success"] if result["score"] >= 60 else COLORS["danger"]
        score_frame = tk.Frame(stats_frame, bg=COLORS["bg_card"])
        score_frame.pack(side="left", padx=30)
        tk.Label(score_frame, text=f"{result['score']:.1f}", font=("Microsoft YaHei UI", 48, "bold"),
                 fg=score_color, bg=COLORS["bg_card"]).pack()
        tk.Label(score_frame, text="得分(%)", font=FONT_BODY,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack()

        stat_items = [
            ("总题数", result["total"]),
            ("已作答", result["answered"]),
            ("答对", result["correct"]),
            ("答错", result["wrong"]),
        ]
        if result["used_seconds"] > 0:
            mm = result["used_seconds"] // 60
            ss = result["used_seconds"] % 60
            stat_items.append(("用时", f"{mm:02d}:{ss:02d}"))

        for label, value in stat_items:
            f = tk.Frame(stats_frame, bg=COLORS["bg_card"])
            f.pack(side="left", padx=20)
            tk.Label(f, text=str(value), font=FONT_HEADING,
                     fg=COLORS["primary"], bg=COLORS["bg_card"]).pack()
            tk.Label(f, text=label, font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack()

        # 错题回顾
        if result["wrong_list"]:
            wrong_card = tk.Frame(self.main_container, bg=COLORS["bg_card"],
                                  highlightbackground=COLORS["border_light"], highlightthickness=1)
            wrong_card.pack(fill="both", expand=True, padx=10, pady=10)

            tk.Label(wrong_card, text=f"错题回顾（共 {len(result['wrong_list'])} 题）",
                     font=FONT_HEADING, fg=COLORS["danger"], bg=COLORS["bg_card"]).pack(anchor="w", padx=20, pady=(15, 5))

            # 支持滚动的内容区
            canvas_frame = tk.Frame(wrong_card, bg=COLORS["bg_card"])
            canvas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

            canvas = tk.Canvas(canvas_frame, bg=COLORS["bg_card"], highlightthickness=0, height=400)
            scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scroll_inner = tk.Frame(canvas, bg=COLORS["bg_card"])

            scroll_inner.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            canvas.create_window((0, 0), window=scroll_inner, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            for i, item in enumerate(result["wrong_list"]):
                self._render_wrong_item(scroll_inner, i, item)

        # 底部按钮
        btn_bar = tk.Frame(self.main_container, bg=COLORS["bg_content"])
        btn_bar.pack(fill="x", padx=10, pady=(5, 15))

        retry_btn = self.create_button(btn_bar, "重新考试（同样设置）", command=self._retry_exam, style="primary")
        retry_btn.pack(side="right", padx=5)

        back_btn = self.create_button(btn_bar, "返回设置", command=self._back_to_setup, style="secondary")
        back_btn.pack(side="right", padx=5)

    def _render_wrong_item(self, parent, idx, item):
        q = item["question"]
        selected = item.get("selected") or "未作答"
        correct = item.get("correct") or "-"

        frame = tk.Frame(parent, bg=COLORS["bg_card"],
                         highlightbackground=COLORS["border_light"], highlightthickness=1)
        frame.pack(fill="x", pady=6)

        header = tk.Frame(frame, bg=COLORS["light"])
        header.pack(fill="x")
        tk.Label(header, text=f"错题 {idx + 1}", font=(FONT_BODY[0], FONT_BODY[1], "bold"),
                 fg=COLORS["danger"], bg=COLORS["light"]).pack(side="left", padx=10, pady=6)
        subj = q.get("subject", "")
        chap = q.get("chapter", "")
        extra = f"{subj}"
        if chap:
            extra += f" · {chap}"
        tk.Label(header, text=extra, font=FONT_SMALL,
                 fg=COLORS["text_secondary"], bg=COLORS["light"]).pack(side="right", padx=10, pady=6)

        tk.Label(frame, text=q.get("question", ""), font=FONT_BODY,
                 fg=COLORS["text_main"], bg=COLORS["bg_card"],
                 wraplength=850, justify="left").pack(anchor="w", padx=15, pady=(10, 8))

        for opt in q.get("options", []):
            opt_letter = opt.strip()[0] if opt.strip() else ""
            if opt_letter == correct:
                fg = COLORS["success"]
                font = (FONT_BODY[0], FONT_BODY[1], "bold")
                prefix = "✓ "
            elif selected == opt_letter:
                fg = COLORS["wrong"]
                font = (FONT_BODY[0], FONT_BODY[1], "bold")
                prefix = "✗ "
            else:
                fg = COLORS["text_main"]
                font = FONT_BODY
                prefix = "  "
            tk.Label(frame, text=f"{prefix}{opt}", font=font, fg=fg, bg=COLORS["bg_card"],
                     wraplength=850, justify="left").pack(anchor="w", padx=15, pady=1)

        meta = tk.Frame(frame, bg=COLORS["bg_card"])
        meta.pack(fill="x", padx=15, pady=(5, 0))
        tk.Label(meta, text=f"你的答案: {selected}", font=FONT_BODY,
                 fg=COLORS["wrong"], bg=COLORS["bg_card"]).pack(side="left")
        tk.Label(meta, text=f"   正确答案: {correct}", font=FONT_BODY,
                 fg=COLORS["success"], bg=COLORS["bg_card"]).pack(side="left")

        exp = q.get("explanation", "")
        if exp:
            exp_frame = tk.Frame(frame, bg=COLORS["light"])
            exp_frame.pack(fill="x", padx=10, pady=10)
            tk.Label(exp_frame, text="解析:", font=(FONT_BODY[0], FONT_BODY[1], "bold"),
                     fg=COLORS["primary"], bg=COLORS["light"]).pack(anchor="w", padx=10, pady=(8, 2))
            tk.Label(exp_frame, text=exp, font=FONT_BODY,
                     fg=COLORS["text_main"], bg=COLORS["light"],
                     wraplength=850, justify="left").pack(anchor="w", padx=10, pady=(0, 10))

    def _retry_exam(self):
        subject_key = self.subject_var.get() if self.subject_var else self.ALL_SUBJECTS_KEY
        fetch_subject = None if subject_key == self.ALL_SUBJECTS_KEY else subject_key
        count = self.exam_count or 20
        time_limit = self.exam_time_limit or 0

        questions = self.data_manager.get_random_questions(fetch_subject, count)
        if not questions:
            messagebox.showinfo("提示", "题库中没有可用的题目")
            return

        self.exam_questions = questions
        self.exam_count = len(questions)
        self.exam_answers = {}
        self.current_index = 0
        if time_limit > 0:
            self.total_seconds = time_limit * 60
            self.remaining_seconds = self.total_seconds
        else:
            self.total_seconds = 0
            self.remaining_seconds = 0

        self.phase = "exam"
        self._redraw()
        if time_limit > 0:
            self._start_timer()
        self.set_status(f"重新考试 - {self.exam_subject} 共 {self.exam_count} 题")

    def _back_to_setup(self):
        self._stop_timer()
        self.phase = "setup"
        self._redraw()
        self.set_status("返回设置页")
