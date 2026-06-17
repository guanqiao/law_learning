# 错题本练习页面
"""
WrongQuestionsPage: 错题本浏览与重做练习
提供浏览（按科目分组查看错题）和重做（类练习页面交互）两种模式
"""

import tkinter as tk
from tkinter import messagebox
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class WrongQuestionsPage(BasePage):
    """错题本练习页面"""

    def __init__(self, parent, data_manager, progress_manager, app_state, on_status_update):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

        # 模式: "browse"（浏览）/ "practice"（重做）
        self.mode = "browse"

        # 重做模式状态
        self.practice_questions = []
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}

        # 主容器 - 用于在模式切换时清除/重建
        self.content_container = None

    def build(self):
        """构建页面"""
        self._render_browse_mode()

    def refresh(self):
        """刷新页面（进入页面时或操作后刷新）"""
        for w in self.frame.winfo_children():
            w.destroy()

        if self.mode == "browse":
            self._render_browse_mode()
        else:
            self._render_practice_mode()

    # =================================================================
    # 模式1: 错题浏览
    # =================================================================

    def _render_browse_mode(self):
        """渲染浏览模式"""
        for w in self.frame.winfo_children():
            w.destroy()

        self.mode = "browse"

        # 标题
        self.create_title(self.frame, "错题本练习", "查看并复习答错的题目，掌握即移除")

        # 获取错题数据
        all_wrong = self.progress_manager.get_wrong_questions()
        total = len(all_wrong)

        # 统计信息栏
        stats_frame = tk.Frame(self.frame, bg=COLORS["bg_content"])
        stats_frame.pack(fill="x", pady=(0, 15))

        tk.Label(stats_frame, text=f"总错题数: {total}",
                 font=FONT_HEADING, fg=COLORS["danger"],
                 bg=COLORS["bg_content"]).pack(side="left", padx=(0, 20))

        # 操作按钮
        action_frame = tk.Frame(self.frame, bg=COLORS["bg_content"])
        action_frame.pack(fill="x", pady=(0, 10))

        redo_all_btn = self.create_button(action_frame, "全部重做",
                                          command=self._redo_all, style="primary")
        redo_all_btn.pack(side="left", padx=5)

        refresh_btn = self.create_button(action_frame, "刷新列表",
                                         command=self.refresh, style="secondary")
        refresh_btn.pack(side="left", padx=5)

        # 滚动容器
        scroll_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        scroll_container.pack(fill="both", expand=True)

        canvas = tk.Canvas(scroll_container, bg=COLORS["bg_content"],
                           highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        inner_frame = tk.Frame(canvas, bg=COLORS["bg_content"])

        inner_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 鼠标滚轮支持
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        if total == 0:
            # 空数据提示
            empty_frame = tk.Frame(inner_frame, bg=COLORS["bg_content"])
            empty_frame.pack(expand=True, pady=60)

            tk.Label(empty_frame, text="🎉", font=("Microsoft YaHei UI", 48),
                     bg=COLORS["bg_content"]).pack(pady=10)
            tk.Label(empty_frame, text="暂无错题记录！继续加油！",
                     font=FONT_TITLE, fg=COLORS["primary"],
                     bg=COLORS["bg_content"]).pack(pady=10)
            tk.Label(empty_frame, text="答错的题目会自动收录到错题本，方便集中复习。\n保持正确率，做最稳的法考人！",
                     font=FONT_BODY, fg=COLORS["text_secondary"],
                     bg=COLORS["bg_content"], justify="center").pack(pady=10)

            self.set_status("错题本空空如也，继续保持！")
            return

        # 按科目分组
        grouped = {}
        for wq in all_wrong:
            subj = wq.get("subject", "未分类")
            grouped.setdefault(subj, []).append(wq)

        # 显示分组统计
        subject_count_text = " | ".join(
            [f"{subj}: {len(qs)}题" for subj, qs in grouped.items()]
        )
        tk.Label(stats_frame, text=subject_count_text,
                 font=FONT_SMALL, fg=COLORS["text_secondary"],
                 bg=COLORS["bg_content"]).pack(side="left")

        # 渲染各科目标题和题目
        for subj, qs in grouped.items():
            group_frame = tk.LabelFrame(inner_frame, text=f"{subj}（{len(qs)} 题）",
                                        font=FONT_HEADING, fg=COLORS["primary"],
                                        bg=COLORS["bg_content"], bd=1, relief="solid",
                                        padx=10, pady=10)
            group_frame.pack(fill="x", pady=8)

            for idx, q in enumerate(qs, 1):
                self._render_question_card(group_frame, q, idx)

        self.set_status(f"错题本共 {total} 题，已按科目分组")

    def _render_question_card(self, parent, question, idx):
        """渲染单个错题卡片（浏览模式）"""
        card = tk.Frame(parent, bg=COLORS["bg_card"], bd=1, relief="solid")
        card.pack(fill="x", pady=5, padx=5)

        # 题目主体
        body = tk.Frame(card, bg=COLORS["bg_card"])
        body.pack(fill="x", padx=10, pady=(8, 4))

        q_id = question.get("id", 0)
        q_text = question.get("question", "")
        answer = question.get("answer", "")

        tk.Label(body, text=f"【错题 {idx}】ID:{q_id}",
                 font=FONT_SMALL, fg=COLORS["text_secondary"],
                 bg=COLORS["bg_card"]).pack(anchor="w")

        tk.Label(body, text=q_text, font=FONT_BODY,
                 fg=COLORS["text_main"], bg=COLORS["bg_card"],
                 wraplength=850, justify="left").pack(anchor="w", pady=(3, 5))

        # 选项（淡色显示）
        options = question.get("options", [])
        for opt in options:
            opt_letter = opt.strip()[0] if opt.strip() else ""
            is_correct = opt_letter == answer or opt_letter in answer
            if is_correct:
                tk.Label(body, text=f"  ✓ {opt}",
                         font=(FONT_SMALL[0], FONT_SMALL[1], "bold"),
                         fg=COLORS["success"], bg=COLORS["bg_card"],
                         anchor="w").pack(anchor="w")
            else:
                tk.Label(body, text=f"    {opt}",
                         font=FONT_SMALL, fg=COLORS["text_secondary"],
                         bg=COLORS["bg_card"], anchor="w").pack(anchor="w")

        tk.Label(body, text=f"正确答案: {answer}",
                 font=(FONT_SMALL[0], FONT_SMALL[1], "bold"),
                 fg=COLORS["success"], bg=COLORS["bg_card"]).pack(anchor="w", pady=(5, 0))

        # 按钮区
        btn_bar = tk.Frame(card, bg=COLORS["bg_card"])
        btn_bar.pack(fill="x", padx=10, pady=(5, 8))

        redo_btn = self.create_button(btn_bar, "重做此题",
                                      command=lambda q=question: self._redo_single(q),
                                      style="primary")
        redo_btn.pack(side="left", padx=5)

        mastered_btn = self.create_button(btn_bar, "标记已掌握",
                                          command=lambda s=question.get("subject", ""),
                                          qid=q_id: self._mark_mastered(s, qid),
                                          style="success")
        mastered_btn.pack(side="left", padx=5)

    def _mark_mastered(self, subject, question_id):
        """标记题目为已掌握（从错题本移除）"""
        if self.progress_manager.remove_wrong_question(subject, question_id):
            self.set_status(f"已移除题目（已掌握）: {subject} #{question_id}")
            self.refresh()
        else:
            self.set_status("操作失败")

    # =================================================================
    # 模式切换入口
    # =================================================================

    def _redo_all(self):
        """全部重做"""
        all_wrong = self.progress_manager.get_wrong_questions()
        if not all_wrong:
            messagebox.showinfo("提示", "错题本为空，无需重做")
            return
        self.practice_questions = list(all_wrong)
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self._render_practice_mode()
        self.set_status(f"开始重做错题 - 共 {len(self.practice_questions)} 题")

    def _redo_single(self, question):
        """重做单个题目"""
        self.practice_questions = [question]
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self._render_practice_mode()
        self.set_status(f"重做题目: {question.get('subject', '')}")

    # =================================================================
    # 模式2: 重做练习
    # =================================================================

    def _render_practice_mode(self):
        """渲染重做练习模式"""
        for w in self.frame.winfo_children():
            w.destroy()

        self.mode = "practice"

        # 标题
        title_text = "错题重做练习"
        subtitle = f"共 {len(self.practice_questions)} 题 · 进度 {self.current_index + 1}/{len(self.practice_questions)}"
        self.create_title(self.frame, title_text, subtitle)

        # 返回按钮栏
        top_bar = tk.Frame(self.frame, bg=COLORS["bg_content"])
        top_bar.pack(fill="x", pady=(0, 10))

        back_btn = self.create_button(top_bar, "← 返回浏览",
                                      command=self._exit_practice, style="secondary")
        back_btn.pack(side="left", padx=5)

        # 题目容器
        self.question_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        self.question_container.pack(fill="both", expand=True)

        if not self.practice_questions or self.current_index >= len(self.practice_questions):
            self._render_practice_complete()
            return

        self._render_practice_question()

    def _render_practice_question(self):
        """渲染当前重做题目"""
        for w in self.question_container.winfo_children():
            w.destroy()

        q = self.practice_questions[self.current_index]

        # 信息栏
        info_frame = tk.Frame(self.question_container, bg=COLORS["light"])
        info_frame.pack(fill="x", pady=(0, 10))

        subject = q.get("subject", "")
        info_text = f"科目: {subject} | 进度: {self.current_index + 1}/{len(self.practice_questions)}"
        tk.Label(info_frame, text=info_text, font=FONT_SMALL,
                 fg=COLORS["text_secondary"], bg=COLORS["light"]).pack(side="left", padx=10, pady=8)

        # 题目
        tk.Label(self.question_container, text=f"第 {self.current_index + 1} 题",
                 font=FONT_HEADING, fg=COLORS["primary"],
                 bg=COLORS["bg_content"]).pack(anchor="w", pady=(5, 10))

        q_text = q.get("question", "")
        tk.Label(self.question_container, text=q_text, font=FONT_BODY,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"],
                 wraplength=900, justify="left").pack(anchor="w", pady=(0, 15))

        # 选项
        self.option_vars = {}
        options = q.get("options", [])
        correct_answer = q.get("answer", "")

        for opt in options:
            opt_letter = opt.strip()[0] if opt.strip() else ""
            var = tk.StringVar(value="")
            self.option_vars[opt] = var

            is_selected = self.answer_history.get(self.current_index, {}).get("selected") == opt_letter
            is_correct = opt_letter == correct_answer or opt_letter in correct_answer

            fg = COLORS["text_main"]
            font = FONT_BODY
            if self.is_answer_shown:
                if is_correct:
                    fg = COLORS["success"]
                    font = (FONT_BODY[0], FONT_BODY[1], "bold")
                elif is_selected:
                    fg = COLORS["danger"]
                    font = (FONT_BODY[0], FONT_BODY[1], "bold")

            rb = tk.Radiobutton(self.question_container, text=opt, variable=var,
                                value=opt_letter, font=font, fg=fg,
                                bg=COLORS["bg_content"], anchor="w",
                                padx=15, pady=8, cursor="hand2",
                                command=lambda l=opt_letter: self._practice_select(l))
            rb.pack(fill="x", pady=2)

        # 解析区（提交后显示）
        if self.is_answer_shown:
            self._render_practice_explanation(q)

        # 按钮区
        btn_frame = tk.Frame(self.question_container, bg=COLORS["bg_content"])
        btn_frame.pack(fill="x", pady=20)

        if not self.is_answer_shown:
            submit_btn = self.create_button(btn_frame, "提交答案",
                                            command=self._practice_submit, style="primary")
            submit_btn.pack(side="left", padx=5)

            exit_btn = self.create_button(btn_frame, "退出练习",
                                          command=self._exit_practice, style="secondary")
            exit_btn.pack(side="left", padx=5)
        else:
            # 答对时提供"标记已掌握"按钮
            record = self.answer_history.get(self.current_index, {})
            if record.get("correct"):
                mastered_btn = self.create_button(btn_frame, "标记已掌握",
                                                  command=self._practice_mark_mastered,
                                                  style="success")
                mastered_btn.pack(side="left", padx=5)

            if self.current_index > 0:
                prev_btn = self.create_button(btn_frame, "上一题",
                                              command=self._practice_prev, style="secondary")
                prev_btn.pack(side="left", padx=5)

            next_text = "下一题" if self.current_index < len(self.practice_questions) - 1 else "完成"
            next_btn = self.create_button(btn_frame, next_text,
                                          command=self._practice_next, style="primary")
            next_btn.pack(side="left", padx=5)

            exit_btn = self.create_button(btn_frame, "退出练习",
                                          command=self._exit_practice, style="secondary")
            exit_btn.pack(side="left", padx=5)

    def _render_practice_explanation(self, q):
        """重做模式下显示解析"""
        exp_frame = tk.LabelFrame(self.question_container, text="答案解析",
                                  font=FONT_HEADING, fg=COLORS["primary"],
                                  bg=COLORS["bg_content"], bd=1, relief="solid")
        exp_frame.pack(fill="x", pady=15, padx=5)

        answer = q.get("answer", "")
        tk.Label(exp_frame, text=f"正确答案: {answer}",
                 font=(FONT_BODY[0], FONT_BODY[1], "bold"),
                 fg=COLORS["success"], bg=COLORS["bg_content"]).pack(anchor="w", padx=15, pady=(10, 5))

        explanation = q.get("explanation", "")
        if explanation:
            tk.Label(exp_frame, text=explanation, font=FONT_BODY,
                     fg=COLORS["text_main"], bg=COLORS["bg_content"],
                     wraplength=850, justify="left").pack(anchor="w", padx=15, pady=(0, 15))
        else:
            tk.Label(exp_frame, text="（暂无解析）", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(
                anchor="w", padx=15, pady=(0, 15))

    def _render_practice_complete(self):
        """重做完成页"""
        done_frame = tk.Frame(self.question_container, bg=COLORS["bg_content"])
        done_frame.pack(expand=True, pady=30)

        tk.Label(done_frame, text="🎯", font=("Microsoft YaHei UI", 48),
                 bg=COLORS["bg_content"]).pack(pady=10)

        tk.Label(done_frame, text="错题重做完成!", font=FONT_TITLE,
                 fg=COLORS["primary"], bg=COLORS["bg_content"]).pack(pady=10)

        total = len(self.practice_questions)
        answered = len([1 for k, v in self.answer_history.items() if v])
        correct = len([1 for k, v in self.answer_history.items() if v.get("correct")])
        accuracy = (correct / answered * 100) if answered > 0 else 0

        stats_text = f"共 {total} 题\n已答 {answered} 题\n答对 {correct} 题\n正确率 {accuracy:.1f}%"
        tk.Label(done_frame, text=stats_text, font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"],
                 justify="center").pack(pady=20)

        btn_line = tk.Frame(done_frame, bg=COLORS["bg_content"])
        btn_line.pack(pady=10)

        back_btn = self.create_button(btn_line, "返回错题本",
                                      command=self._exit_practice, style="primary")
        back_btn.pack(side="left", padx=10)

        if total > 0:
            again_btn = self.create_button(btn_line, "再做一遍",
                                           command=self._redo_all, style="success")
            again_btn.pack(side="left", padx=10)

        self.set_status(f"重做完成 - 正确率 {accuracy:.1f}%")

    # -------- 重做模式交互 --------

    def _practice_select(self, letter):
        """重做模式选择选项"""
        if self.is_answer_shown:
            return
        self.selected_option = letter

    def _practice_submit(self):
        """重做模式提交答案"""
        if self.selected_option is None:
            messagebox.showwarning("提示", "请先选择一个答案")
            return

        q = self.practice_questions[self.current_index]
        correct_answer = q.get("answer", "")
        is_correct = self.selected_option == correct_answer or self.selected_option in correct_answer

        self.answer_history[self.current_index] = {
            "selected": self.selected_option,
            "correct": is_correct
        }

        # 更新进度
        if "id" in q:
            subject = q.get("subject", "")
            self.progress_manager.record_answer(q["id"], subject, is_correct)

        self.is_answer_shown = True
        self._render_practice_question()
        status = "回答正确 ✓" if is_correct else "回答错误 ✗"
        self.set_status(status)

    def _practice_mark_mastered(self):
        """重做模式下标记已掌握"""
        q = self.practice_questions[self.current_index]
        subject = q.get("subject", "")
        qid = q.get("id", 0)
        if self.progress_manager.remove_wrong_question(subject, qid):
            self.set_status(f"已掌握 - 已从错题本移除: {subject} #{qid}")
            # 刷新当前题目状态 - 简单提示后继续
            messagebox.showinfo("成功", f"题目已从错题本移除！\n{subject} #{qid}")
        else:
            self.set_status("操作失败")

    def _practice_prev(self):
        """重做模式上一题"""
        if self.current_index > 0:
            self.current_index -= 1
            self.is_answer_shown = self.current_index in self.answer_history
            self.selected_option = None
            if self.is_answer_shown:
                self.selected_option = self.answer_history[self.current_index].get("selected")
            self._render_practice_mode()

    def _practice_next(self):
        """重做模式下一题"""
        if self.current_index < len(self.practice_questions) - 1:
            self.current_index += 1
            self.is_answer_shown = self.current_index in self.answer_history
            self.selected_option = None
            if self.is_answer_shown:
                self.selected_option = self.answer_history[self.current_index].get("selected")
            self._render_practice_mode()
        else:
            self._render_practice_complete()

    def _exit_practice(self):
        """退出重做模式，返回浏览"""
        self.mode = "browse"
        self._render_browse_mode()
        self.set_status("已返回错题本浏览")
