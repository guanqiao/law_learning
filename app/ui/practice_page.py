# -*- coding: utf-8 -*-
"""
题库练习页面
=================================
PracticePage: 按科目练习题库，支持答题、查看解析、收藏、错题记录
优化设计：
- 整个页面在一个可滚动区域内
- 题目进度导航条
- 每页只显示一道题目，避免重复
- 支持题目定位跳转
"""

import tkinter as tk
from tkinter import messagebox
from .base_page import BasePage
from .theme import COLORS, FONT_BODY, FONT_HEADING, FONT_TITLE, FONT_SMALL


class PracticePage(BasePage):
    """题库练习页面"""

    def __init__(self, parent, data_manager, progress_manager, app_state, on_status_update):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

        self.current_subject = None
        self.current_questions = []
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self.search_mode = False

        self.subject_var = None
        self.search_entry = None

    def build(self):
        """构建页面"""
        self.scrollbar = tk.Scrollbar(self.frame, orient="vertical")
        self.scrollbar.pack(side="right", fill="y")

        self.canvas = tk.Canvas(self.frame, bg=COLORS["bg_content"],
                               yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar.config(command=self.canvas.yview)

        self.content_frame = tk.Frame(self.canvas, bg=COLORS["bg_content"])
        self.canvas_window_id = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw")

        self.content_frame.bind("<Configure>", self._on_content_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)

        self._build_static_content()
        self._load_initial_data()

    def _build_static_content(self):
        """构建静态内容（只执行一次）"""
        self.create_title(self.content_frame, "题库练习", "选择科目开始答题练习")

        search_frame = tk.Frame(self.content_frame, bg=COLORS["bg_content"])
        search_frame.pack(fill="x", pady=(0, 10))

        tk.Label(search_frame, text="搜索:", font=FONT_BODY,
                bg=COLORS["bg_content"]).pack(side="left")

        self.search_entry = tk.Entry(search_frame, font=FONT_BODY, width=30,
                                    relief="solid", bd=1)
        self.search_entry.pack(side="left", padx=10)

        search_btn = self.create_button(search_frame, "搜索题目", command=self._do_search, style="secondary")
        search_btn.pack(side="left", padx=5)

        clear_btn = self.create_button(search_frame, "清除搜索", command=self._clear_search, style="secondary")
        clear_btn.pack(side="left")

        subject_frame = tk.Frame(self.content_frame, bg=COLORS["bg_content"])
        subject_frame.pack(fill="x", pady=(0, 15))

        tk.Label(subject_frame, text="选择科目: ", font=FONT_BODY,
                bg=COLORS["bg_content"]).pack(side="left")

        self.subject_var = tk.StringVar()
        subjects = self.data_manager.get_subjects()
        self.subject_var.set(subjects[0] if subjects else "")

        for subj in subjects:
            rb = tk.Radiobutton(subject_frame, text=subj, variable=self.subject_var,
                               value=subj, font=FONT_BODY, bg=COLORS["bg_content"],
                               command=self._on_subject_change)
            rb.pack(side="left", padx=8)

        self.progress_frame = tk.Frame(self.content_frame, bg=COLORS["bg_content"])
        self.progress_frame.pack(fill="x", pady=(0, 15))

        self.question_container = tk.Frame(self.content_frame, bg=COLORS["bg_content"])
        self.question_container.pack(fill="both", expand=True)

    def _load_initial_data(self):
        """加载初始数据"""
        self._on_subject_change()

    # -------- 滚动条相关 --------

    def _on_content_configure(self, event):
        """当内容大小变化时更新canvas滚动区域"""
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        self.canvas.itemconfig(self.canvas_window_id, width=self.canvas.winfo_width())

    def _on_mouse_wheel(self, event):
        """处理鼠标滚轮事件"""
        canvas = self.canvas
        if canvas.winfo_containing(event.x_root, event.y_root):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # -------- 科目切换 --------

    def _on_subject_change(self):
        """切换科目"""
        self.current_subject = self.subject_var.get()
        self.current_questions = self.data_manager.get_questions(self.current_subject)
        self._remove_duplicate_questions()
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self.search_mode = False
        self.canvas.yview_moveto(0)
        self._render_progress()
        self._render_question()
        self.set_status(f"{self.current_subject} - 共 {len(self.current_questions)} 题")

    def _remove_duplicate_questions(self):
        """移除重复题目"""
        seen = set()
        unique = []
        for q in self.current_questions:
            q_text = q.get("question", "")
            if q_text not in seen:
                seen.add(q_text)
                unique.append(q)
        if len(unique) != len(self.current_questions):
            self.current_questions = unique
            print(f"移除了 {len(self.current_questions) - len(unique)} 道重复题目")

    # -------- 搜索 --------

    def _do_search(self):
        """执行搜索"""
        keyword = self.search_entry.get().strip()
        if not keyword:
            self._on_subject_change()
            return
        results = self.data_manager.search_questions(keyword)
        if not results:
            messagebox.showinfo("搜索结果", f"未找到包含 '{keyword}' 的题目")
            return
        self._remove_duplicate_questions()
        self.current_subject = f"搜索: {keyword}"
        self.current_questions = results
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self.search_mode = True
        self.canvas.yview_moveto(0)
        self._render_progress()
        self._render_question()
        self.set_status(f"搜索结果 - 共 {len(results)} 题匹配 '{keyword}'")

    def _clear_search(self):
        """清除搜索"""
        self.search_entry.delete(0, "end")
        self._on_subject_change()

    # -------- 进度条 --------

    def _render_progress(self):
        """渲染题目进度导航"""
        for w in self.progress_frame.winfo_children():
            w.destroy()

        total = len(self.current_questions)
        if total == 0:
            return

        progress_canvas = tk.Canvas(self.progress_frame, height=40, bg=COLORS["bg_content"])
        progress_canvas.pack(fill="x")

        bar_height = 20
        bar_y = 10
        bar_width = progress_canvas.winfo_width() - 40 if progress_canvas.winfo_width() > 40 else 600

        progress_canvas.create_rectangle(20, bar_y, bar_width + 20, bar_y + bar_height,
                                        fill=COLORS["light"], outline="")

        if total > 0:
            progress = (self.current_index / total) * bar_width
            progress_canvas.create_rectangle(20, bar_y, 20 + progress, bar_y + bar_height,
                                            fill=COLORS["primary"], outline="")

        progress_canvas.create_text(bar_width + 40, bar_y + bar_height / 2,
                                   text=f"{self.current_index + 1}/{total}",
                                   font=FONT_BODY, fill=COLORS["text_main"])

        button_frame = tk.Frame(self.progress_frame, bg=COLORS["bg_content"])
        button_frame.pack(fill="x", pady=(5, 0))

        page_size = 10
        start_page = (self.current_index // page_size) * page_size
        end_page = min(start_page + page_size, total)

        for i in range(start_page, end_page):
            btn_text = str(i + 1)
            btn_bg = COLORS["primary"] if i == self.current_index else COLORS["light"]
            btn_fg = COLORS["white"] if i == self.current_index else COLORS["text_main"]
            
            btn = tk.Button(button_frame, text=btn_text, font=FONT_SMALL,
                           bg=btn_bg, fg=btn_fg, relief="flat", cursor="hand2",
                           width=3, height=1,
                           command=lambda idx=i: self._jump_to_question(idx))
            btn.pack(side="left", padx=2)

        if start_page > 0:
            prev_btn = tk.Button(button_frame, text="<<", font=FONT_SMALL,
                                bg=COLORS["light"], fg=COLORS["text_main"],
                                relief="flat", cursor="hand2",
                                command=lambda: self._navigate_pages(-1))
            prev_btn.pack(side="left", padx=5)

        if end_page < total:
            next_btn = tk.Button(button_frame, text=">>", font=FONT_SMALL,
                                bg=COLORS["light"], fg=COLORS["text_main"],
                                relief="flat", cursor="hand2",
                                command=lambda: self._navigate_pages(1))
            next_btn.pack(side="right", padx=5)

    def _navigate_pages(self, direction):
        """翻页导航"""
        total = len(self.current_questions)
        page_size = 10
        current_page = self.current_index // page_size
        
        if direction == -1 and current_page > 0:
            self._jump_to_question(max(0, (current_page - 1) * page_size))
        elif direction == 1 and (current_page + 1) * page_size < total:
            self._jump_to_question(min(total - 1, (current_page + 1) * page_size))

    def _jump_to_question(self, index):
        """跳转到指定题目"""
        if 0 <= index < len(self.current_questions):
            self.current_index = index
            self.is_answer_shown = self.current_index in self.answer_history
            self.selected_option = None
            if self.is_answer_shown:
                self.selected_option = self.answer_history[self.current_index].get("selected")
            self.canvas.yview_moveto(0)
            self._render_progress()
            self._render_question()

    # -------- 题目渲染 --------

    def _render_question(self):
        """渲染当前题目"""
        for w in self.question_container.winfo_children():
            w.destroy()

        if not self.current_questions or self.current_index >= len(self.current_questions):
            self._render_complete()
            return

        q = self.current_questions[self.current_index]

        info_frame = tk.Frame(self.question_container, bg=COLORS["light"])
        info_frame.pack(fill="x", pady=(0, 10))

        q_type = q.get("type", "单选")
        subject = q.get("subject", self.current_subject)
        chapter = q.get("chapter", "")
        info_text = f"科目: {subject}"
        if chapter:
            info_text += f" | 章节: {chapter}"
        info_text += f" | 题型: {q_type}"
        info_text += f" | 进度: {self.current_index + 1}/{len(self.current_questions)}"

        tk.Label(info_frame, text=info_text, font=FONT_SMALL,
                fg=COLORS["text_secondary"], bg=COLORS["light"]).pack(side="left", padx=10, pady=8)

        is_fav = False
        if not self.search_mode and "id" in q:
            is_fav = self.progress_manager.is_favorite(subject, q["id"])

        fav_text = "★ 已收藏" if is_fav else "☆ 收藏"
        fav_color = COLORS["warning"] if is_fav else COLORS["primary"]
        fav_btn = tk.Button(info_frame, text=fav_text, font=FONT_SMALL,
                           bg=fav_color, fg=COLORS["white"],
                           relief="flat", cursor="hand2", padx=10, pady=4,
                           command=lambda: self._toggle_favorite())
        fav_btn.pack(side="right", padx=10, pady=5)

        tk.Label(self.question_container, text=f"第 {self.current_index + 1} 题",
                font=FONT_HEADING, fg=COLORS["primary"], bg=COLORS["bg_content"]).pack(anchor="w", pady=(5, 10))

        q_text = q.get("question", "")
        tk.Label(self.question_container, text=q_text, font=FONT_BODY,
                fg=COLORS["text_main"], bg=COLORS["bg_content"],
                wraplength=950, justify="left").pack(anchor="w", pady=(0, 15))

        options = q.get("options", [])
        correct_answer = q.get("answer", "")

        self.selected_var = tk.StringVar(value="")

        saved_selected = self.answer_history.get(self.current_index, {}).get("selected", "")
        if saved_selected:
            self.selected_var.set(saved_selected)

        for opt in options:
            if isinstance(opt, dict):
                opt_letter = opt.get("label", "")
                opt_text = opt.get("text", "")
                display_text = f"{opt_letter}. {opt_text}" if opt_letter and opt_text else opt_text
            else:
                opt_letter = opt.strip()[0] if opt.strip() else ""
                display_text = opt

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

            rb = tk.Radiobutton(self.question_container, text=display_text, variable=self.selected_var,
                               value=opt_letter, font=font, fg=fg,
                               bg=COLORS["bg_content"], anchor="w",
                               padx=15, pady=8, cursor="hand2",
                               command=lambda l=opt_letter: self._select_option(l))
            rb.pack(fill="x", pady=2)

        if self.is_answer_shown:
            self._render_explanation(q)

        btn_frame = tk.Frame(self.question_container, bg=COLORS["bg_content"])
        btn_frame.pack(fill="x", pady=20)

        if not self.is_answer_shown:
            submit_btn = self.create_button(btn_frame, "提交答案", command=self._submit_answer, style="primary")
            submit_btn.pack(side="left", padx=5)
        else:
            if self.current_index > 0:
                prev_btn = self.create_button(btn_frame, "上一题", command=self._prev_question, style="secondary")
                prev_btn.pack(side="left", padx=5)

            next_text = "下一题" if self.current_index < len(self.current_questions) - 1 else "完成"
            next_btn = self.create_button(btn_frame, next_text, command=self._next_question, style="primary")
            next_btn.pack(side="left", padx=5)

    def _render_explanation(self, q):
        """显示答案解析"""
        exp_frame = tk.LabelFrame(self.question_container, text="答案解析",
                                 font=FONT_HEADING, fg=COLORS["primary"],
                                 bg=COLORS["bg_content"], bd=1, relief="solid")
        exp_frame.pack(fill="x", pady=15, padx=5)

        answer = q.get("answer", "")
        ans_label = tk.Label(exp_frame, text=f"正确答案: {answer}",
                            font=(FONT_BODY[0], FONT_BODY[1], "bold"),
                            fg=COLORS["success"], bg=COLORS["bg_content"])
        ans_label.pack(anchor="w", padx=15, pady=(10, 5))

        explanation = q.get("explanation", "") or q.get("analysis", "")
        tk.Label(exp_frame, text=explanation, font=FONT_BODY,
                fg=COLORS["text_main"], bg=COLORS["bg_content"],
                wraplength=900, justify="left").pack(anchor="w", padx=15, pady=(0, 15))

    def _render_complete(self):
        """显示完成页"""
        done_frame = tk.Frame(self.question_container, bg=COLORS["bg_content"])
        done_frame.pack(expand=True, pady=30)

        tk.Label(done_frame, text="🎉", font=("Microsoft YaHei UI", 48),
                bg=COLORS["bg_content"]).pack(pady=10)

        tk.Label(done_frame, text="练习完成!", font=FONT_TITLE,
                fg=COLORS["primary"], bg=COLORS["bg_content"]).pack(pady=10)

        total = len(self.current_questions)
        answered = len([1 for k, v in self.answer_history.items() if v])
        correct = len([1 for k, v in self.answer_history.items() if v.get("correct")])
        accuracy = (correct / answered * 100) if answered > 0 else 0

        stats_text = f"共 {total} 题\n已答 {answered} 题\n答对 {correct} 题\n正确率 {accuracy:.1f}%"
        tk.Label(done_frame, text=stats_text, font=FONT_HEADING,
                fg=COLORS["text_main"], bg=COLORS["bg_content"],
                justify="center").pack(pady=20)

        btn_line = tk.Frame(done_frame, bg=COLORS["bg_content"])
        btn_line.pack(pady=10)

        restart_btn = self.create_button(btn_line, "重新练习", command=self._on_subject_change, style="primary")
        restart_btn.pack(side="left", padx=10)

        random_btn = self.create_button(btn_line, "随机再练", command=self._random_practice, style="success")
        random_btn.pack(side="left", padx=10)

    # -------- 交互 --------

    def _select_option(self, letter):
        """选择选项"""
        if self.is_answer_shown:
            return
        self.selected_option = letter

    def _submit_answer(self):
        """提交答案"""
        if self.selected_option is None:
            messagebox.showwarning("提示", "请先选择一个答案")
            return

        q = self.current_questions[self.current_index]
        correct_answer = q.get("answer", "")
        is_correct = self.selected_option == correct_answer or self.selected_option in correct_answer

        self.answer_history[self.current_index] = {
            "selected": self.selected_option,
            "correct": is_correct
        }

        if not self.search_mode and "id" in q:
            subject = q.get("subject", self.current_subject)
            self.progress_manager.record_answer(q["id"], subject, is_correct)
            if not is_correct:
                self.progress_manager.add_wrong_question(q)

        self.is_answer_shown = True
        self._render_question()
        status = "回答正确 ✓" if is_correct else "回答错误 ✗"
        self.set_status(status)

    def _prev_question(self):
        """上一题"""
        if self.current_index > 0:
            self.current_index -= 1
            self.is_answer_shown = self.current_index in self.answer_history
            self.selected_option = None
            if self.is_answer_shown:
                self.selected_option = self.answer_history[self.current_index].get("selected")
            self.canvas.yview_moveto(0)
            self._render_progress()
            self._render_question()

    def _next_question(self):
        """下一题"""
        if self.current_index < len(self.current_questions) - 1:
            self.current_index += 1
            self.is_answer_shown = self.current_index in self.answer_history
            self.selected_option = None
            if self.is_answer_shown:
                self.selected_option = self.answer_history[self.current_index].get("selected")
            self.canvas.yview_moveto(0)
            self._render_progress()
            self._render_question()
        else:
            self._render_complete()

    def _toggle_favorite(self):
        """切换收藏"""
        q = self.current_questions[self.current_index]
        subject = q.get("subject", self.current_subject)
        qid = q.get("id", 0)
        if self.search_mode:
            messagebox.showinfo("提示", "搜索模式下暂不支持收藏")
            return
        new_state = self.progress_manager.toggle_favorite(subject, qid)
        if new_state:
            self.set_status("已添加到收藏")
        else:
            self.set_status("已取消收藏")
        self._render_question()

    def _random_practice(self):
        """随机练习"""
        questions = self.data_manager.get_questions(self.current_subject)
        if len(questions) <= 5:
            self.current_questions = questions
        else:
            import random
            count = min(10, len(questions))
            self.current_questions = random.sample(questions, count)
        self._remove_duplicate_questions()
        self.current_index = 0
        self.selected_option = None
        self.is_answer_shown = False
        self.answer_history = {}
        self.search_mode = False
        self.canvas.yview_moveto(0)
        self._render_progress()
        self._render_question()
        self.set_status(f"随机练习 - 共 {len(self.current_questions)} 题")

    def refresh(self):
        """刷新页面"""
        self.canvas.yview_moveto(0)
        self._render_progress()
        self._render_question()