"""
2026法考辅助桌面应用
支持：题库练习、知识点笔记、进度管理、背诵模式
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import random
import json
import os
from datetime import datetime
from data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS


class LawExamApp:
    def __init__(self, root):
        self.root = root
        self.root.title("2026法考辅助 - 法律职业资格考试学习助手")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # 数据路径
        self.data_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app")
        os.makedirs(self.data_dir, exist_ok=True)
        self.progress_file = os.path.join(self.data_dir, "progress.json")
        self.notes_file = os.path.join(self.data_dir, "notes.json")
        self.wrong_questions_file = os.path.join(self.data_dir, "wrong_questions.json")
        self.favorites_file = os.path.join(self.data_dir, "favorites.json")

        # 加载数据
        self.load_data()

        # 初始化变量
        self.current_subject = None
        self.current_questions = []
        self.current_question_index = 0
        self.user_answers = {}
        self.selected_options = {}
        self.is_showing_answer = False

        # 背诵模式变量
        self.memory_index = 0
        self.memory_show_back = False
        self.current_memory_category = "全部"

        # 设置主题
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # 自定义颜色
        self.colors = {
            "primary": "#2c5aa0",
            "secondary": "#4a90d9",
            "success": "#28a745",
            "danger": "#dc3545",
            "warning": "#ffc107",
            "light": "#f8f9fa",
            "dark": "#343a40",
            "bg": "#f5f6fa",
            "text": "#2c3e50"
        }

        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 16, "bold"), foreground=self.colors["primary"])
        style.configure("Heading.TLabel", font=("Microsoft YaHei UI", 12, "bold"), foreground=self.colors["text"])
        style.configure("Body.TLabel", font=("Microsoft YaHei UI", 10), foreground=self.colors["text"])

        style.configure("Primary.TButton", font=("Microsoft YaHei UI", 10), background=self.colors["primary"])
        style.configure("Card.TFrame", background="white", relief="flat")

    def load_data(self):
        """加载用户数据"""
        # 加载进度
        if os.path.exists(self.progress_file):
            with open(self.progress_file, "r", encoding="utf-8") as f:
                self.progress = json.load(f)
        else:
            self.progress = self._init_progress()

        # 加载笔记
        if os.path.exists(self.notes_file):
            with open(self.notes_file, "r", encoding="utf-8") as f:
                self.notes = json.load(f)
        else:
            self.notes = {}

        # 加载错题
        if os.path.exists(self.wrong_questions_file):
            with open(self.wrong_questions_file, "r", encoding="utf-8") as f:
                self.wrong_questions = json.load(f)
        else:
            self.wrong_questions = []

        # 加载收藏
        if os.path.exists(self.favorites_file):
            with open(self.favorites_file, "r", encoding="utf-8") as f:
                self.favorites = json.load(f)
        else:
            self.favorites = []

    def save_data(self):
        """保存用户数据"""
        with open(self.progress_file, "w", encoding="utf-8") as f:
            json.dump(self.progress, f, ensure_ascii=False, indent=2)
        with open(self.notes_file, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)
        with open(self.wrong_questions_file, "w", encoding="utf-8") as f:
            json.dump(self.wrong_questions, f, ensure_ascii=False, indent=2)
        with open(self.favorites_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)

    def _init_progress(self):
        """初始化进度数据"""
        progress = {}
        for subject in QUESTIONS.keys():
            progress[subject] = {
                "total": len(QUESTIONS[subject]),
                "completed": 0,
                "correct": 0,
                "wrong": []
            }
        return progress

    def setup_ui(self):
        """设置界面"""
        # 顶部标题栏
        header = tk.Frame(self.root, bg=self.colors["primary"], height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(header, text="2026法考辅助学习助手", font=("Microsoft YaHei UI", 18, "bold"),
                         fg="white", bg=self.colors["primary"])
        title.pack(side="left", padx=20, pady=15)

        # 底部信息栏
        footer = tk.Frame(self.root, bg=self.colors["light"], height=30)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.status_label = tk.Label(footer, text="准备就绪", font=("Microsoft YaHei UI", 9),
                                      fg=self.colors["text"], bg=self.colors["light"])
        self.status_label.pack(side="left", padx=15, pady=5)

        # 左侧导航栏
        nav_frame = tk.Frame(self.root, bg=self.colors["bg"], width=200)
        nav_frame.pack(fill="y", side="left")
        nav_frame.pack_propagate(False)

        nav_title = tk.Label(nav_frame, text="功能导航", font=("Microsoft YaHei UI", 11, "bold"),
                             fg=self.colors["text"], bg=self.colors["bg"])
        nav_title.pack(pady=15)

        # 导航按钮
        nav_items = [
            ("题库练习", self.show_practice),
            ("知识点笔记", self.show_notes),
            ("进度管理", self.show_progress),
            ("背诵模式", self.show_memory)
        ]

        self.nav_buttons = {}
        for text, cmd in nav_items:
            btn = tk.Button(nav_frame, text=text, font=("Microsoft YaHei UI", 10),
                           bg=self.colors["bg"], fg=self.colors["text"],
                           relief="flat", cursor="hand2", anchor="w",
                           padx=20, pady=12, command=cmd)
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[text] = btn

        # 底部导航区域统计
        stats_frame = tk.Frame(nav_frame, bg=self.colors["bg"])
        stats_frame.pack(side="bottom", pady=10, padx=10)

        tk.Label(stats_frame, text="学习统计", font=("Microsoft YaHei UI", 9, "bold"),
                 fg=self.colors["text"], bg=self.colors["bg"]).pack(anchor="w", pady=(10, 5))

        self.stats_label = tk.Label(stats_frame, text=self._get_stats_text(),
                                     font=("Microsoft YaHei UI", 8), fg=self.colors["text"],
                                     bg=self.colors["bg"], justify="left", anchor="w")
        self.stats_label.pack(anchor="w")

        # 主内容区域
        self.content_frame = tk.Frame(self.root, bg="white")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # 默认显示题库练习
        self.show_practice()

    def _get_stats_text(self):
        """获取统计信息"""
        total_questions = sum(p["total"] for p in self.progress.values())
        completed = sum(p["completed"] for p in self.progress.values())
        correct = sum(p["correct"] for p in self.progress.values())
        accuracy = (correct / completed * 100) if completed > 0 else 0
        notes_count = len(self.notes)
        return f"已完成: {completed}/{total_questions}\n正确率: {accuracy:.1f}%\n笔记: {notes_count}篇"

    def clear_content(self):
        """清空内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def set_status(self, text):
        """设置状态栏文本"""
        self.status_label.config(text=text)
        self.stats_label.config(text=self._get_stats_text())

    def show_practice(self):
        """显示题库练习页面"""
        self.clear_content()
        self._highlight_nav("题库练习")

        title = ttk.Label(self.content_frame, text="题库练习", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        # 科目选择区域
        subject_frame = tk.Frame(self.content_frame, bg="white")
        subject_frame.pack(fill="x", pady=(0, 15))

        tk.Label(subject_frame, text="选择科目:", font=("Microsoft YaHei UI", 10, "bold"),
                 bg="white").pack(side="left", padx=(0, 10))

        subjects = list(QUESTIONS.keys())
        self.subject_var = tk.StringVar(value=subjects[0])

        for subject in subjects:
            rb = tk.Radiobutton(subject_frame, text=subject, variable=self.subject_var,
                                value=subject, font=("Microsoft YaHei UI", 10),
                                bg="white", command=self._on_subject_change)
            rb.pack(side="left", padx=10)

        # 快捷功能按钮
        quick_frame = tk.Frame(self.content_frame, bg="white")
        quick_frame.pack(fill="x", pady=(0, 15))

        tk.Label(quick_frame, text="快捷功能:", font=("Microsoft YaHei UI", 10, "bold"),
                 bg="white").pack(side="left", padx=(0, 10))

        tk.Button(quick_frame, text="查看错题本", font=("Microsoft YaHei UI", 9),
                  bg=self.colors["danger"], fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self.show_wrong_questions).pack(side="left", padx=5)

        tk.Button(quick_frame, text="查看收藏", font=("Microsoft YaHei UI", 9),
                  bg=self.colors["warning"], fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self.show_favorites).pack(side="left", padx=5)

        tk.Button(quick_frame, text="随机练习", font=("Microsoft YaHei UI", 9),
                  bg=self.colors["secondary"], fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self._random_practice).pack(side="left", padx=5)

        # 练习内容区域
        self.practice_container = tk.Frame(self.content_frame, bg="white")
        self.practice_container.pack(fill="both", expand=True)

        self._load_practice_questions()

    def _on_subject_change(self):
        """科目选择变化"""
        self._load_practice_questions()

    def _load_practice_questions(self):
        """加载练习题目"""
        for widget in self.practice_container.winfo_children():
            widget.destroy()

        self.current_subject = self.subject_var.get()
        self.current_questions = QUESTIONS[self.current_subject].copy()
        self.current_question_index = 0
        self.user_answers = {}
        self.selected_options = {}
        self.is_showing_answer = False

        self._show_question()

    def _random_practice(self):
        """随机练习所有题目"""
        self.clear_content()
        self._highlight_nav("题库练习")

        title = ttk.Label(self.content_frame, text="随机练习", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        all_questions = []
        for subject, questions in QUESTIONS.items():
            for q in questions:
                all_questions.append({**q, "subject": subject})

        random.shuffle(all_questions)
        self.current_questions = all_questions
        self.current_question_index = 0
        self.user_answers = {}
        self.selected_options = {}
        self.is_showing_answer = False
        self.current_subject = "随机练习"

        self.practice_container = tk.Frame(self.content_frame, bg="white")
        self.practice_container.pack(fill="both", expand=True)

        self._show_question()

    def _show_question(self):
        """显示当前题目"""
        for widget in self.practice_container.winfo_children():
            widget.destroy()

        if self.current_question_index >= len(self.current_questions):
            self._show_practice_complete()
            return

        q = self.current_questions[self.current_question_index]

        # 题目信息栏
        info_frame = tk.Frame(self.practice_container, bg=self.colors["light"])
        info_frame.pack(fill="x", pady=(0, 15))

        subject_name = q.get("subject", self.current_subject)
        tk.Label(info_frame, text=f"科目: {subject_name} | 题型: {q['type']} | 进度: {self.current_question_index + 1}/{len(self.current_questions)}",
                 font=("Microsoft YaHei UI", 9), bg=self.colors["light"],
                 fg=self.colors["text"]).pack(anchor="w", padx=10, pady=8)

        # 收藏按钮
        q_key = f"{subject_name}_{q['id']}"
        is_fav = q_key in self.favorites
        fav_text = "★ 已收藏" if is_fav else "☆ 收藏"
        tk.Button(info_frame, text=fav_text, font=("Microsoft YaHei UI", 9),
                  bg=self.colors["warning"] if is_fav else self.colors["light"],
                  fg="white" if is_fav else self.colors["warning"],
                  relief="flat", cursor="hand2", padx=10,
                  command=lambda: self._toggle_favorite(q, subject_name)).pack(side="right", padx=10, pady=5)

        # 题目内容
        q_frame = tk.Frame(self.practice_container, bg="white")
        q_frame.pack(fill="x", pady=(0, 15))

        tk.Label(q_frame, text=f"第{self.current_question_index + 1}题",
                 font=("Microsoft YaHei UI", 11, "bold"), fg=self.colors["primary"],
                 bg="white").pack(anchor="w", pady=(0, 10))

        tk.Label(q_frame, text=q["question"], font=("Microsoft YaHei UI", 10),
                 fg=self.colors["text"], bg="white", wraplength=800, justify="left").pack(anchor="w")

        # 选项
        options_frame = tk.Frame(self.practice_container, bg="white")
        options_frame.pack(fill="x", pady=15)

        self.option_vars = {}
        options = q["options"]

        for i, opt in enumerate(options):
            var = tk.StringVar(value="")
            self.option_vars[opt] = var

            is_selected = opt in self.selected_options.get(self.current_question_index, [])
            if is_selected:
                var.set(opt)

            rb = tk.Radiobutton(options_frame, text=opt, variable=var, value=opt,
                               font=("Microsoft YaHei UI", 10), bg="white",
                               fg=self.colors["text"], anchor="w", padx=20, pady=8,
                               command=lambda o=opt: self._on_option_select(o))
            rb.pack(fill="x", pady=2)

            # 显示结果颜色
            if self.is_showing_answer:
                if q["answer"] == opt:
                    rb.config(fg=self.colors["success"], font=("Microsoft YaHei UI", 10, "bold"))
                elif opt in self.user_answers.get(self.current_question_index, []) and q["answer"] != opt:
                    rb.config(fg=self.colors["danger"])

        # 答案解析区域
        if self.is_showing_answer:
            self._show_answer_section()

        # 按钮区域
        btn_frame = tk.Frame(self.practice_container, bg="white")
        btn_frame.pack(fill="x", pady=15)

        if not self.is_showing_answer:
            tk.Button(btn_frame, text="提交答案", font=("Microsoft YaHei UI", 10),
                     bg=self.colors["primary"], fg="white", relief="flat",
                     cursor="hand2", padx=30, pady=8, command=self._submit_answer).pack(side="left", padx=5)
        else:
            tk.Button(btn_frame, text="上一题", font=("Microsoft YaHei UI", 10),
                     bg=self.colors["secondary"], fg="white", relief="flat",
                     cursor="hand2", padx=20, pady=8, command=self._prev_question).pack(side="left", padx=5)

            tk.Button(btn_frame, text="下一题", font=("Microsoft YaHei UI", 10),
                     bg=self.colors["primary"], fg="white", relief="flat",
                     cursor="hand2", padx=20, pady=8, command=self._next_question).pack(side="left", padx=5)

    def _on_option_select(self, option):
        """选择选项"""
        if self.is_showing_answer:
            return

        self.selected_options[self.current_question_index] = [option]
        for opt, var in self.option_vars.items():
            if opt == option:
                var.set(option)
            else:
                var.set("")

    def _submit_answer(self):
        """提交答案"""
        if self.current_question_index not in self.selected_options:
            messagebox.showwarning("提示", "请先选择一个答案")
            return

        q = self.current_questions[self.current_question_index]
        user_answer = self.selected_options[self.current_question_index][0]
        is_correct = user_answer == q["answer"]

        # 更新答案记录
        self.user_answers[self.current_question_index] = [user_answer]

        # 更新进度
        subject = q.get("subject", self.current_subject)
        if subject not in self.progress:
            self.progress[subject] = {"total": 0, "completed": 0, "correct": 0, "wrong": []}

        self.progress[subject]["completed"] += 1
        if is_correct:
            self.progress[subject]["correct"] += 1
        else:
            if q["id"] not in self.progress[subject]["wrong"]:
                self.progress[subject]["wrong"].append(q["id"])
            # 添加到错题本
            q_key = f"{subject}_{q['id']}"
            if q_key not in self.wrong_questions:
                self.wrong_questions.append({**q, "subject": subject, "wrong_time": datetime.now().strftime("%Y-%m-%d %H:%M")})

        self.is_showing_answer = True
        self.save_data()
        self._show_question()
        self.set_status(f"{'回答正确！' if is_correct else '回答错误'} - {subject}")

    def _show_answer_section(self):
        """显示答案解析"""
        q = self.current_questions[self.current_question_index]
        is_correct = self.user_answers.get(self.current_question_index, [""])[0] == q["answer"]

        result_frame = tk.Frame(self.practice_container, bg=self.colors["light"])
        result_frame.pack(fill="x", pady=10)

        result_color = self.colors["success"] if is_correct else self.colors["danger"]
        result_text = "回答正确 ✓" if is_correct else "回答错误 ✗"
        tk.Label(result_frame, text=result_text, font=("Microsoft YaHei UI", 11, "bold"),
                 fg=result_color, bg=self.colors["light"]).pack(anchor="w", padx=15, pady=8)

        # 解析
        exp_frame = tk.LabelFrame(self.practice_container, text="答案解析",
                                   font=("Microsoft YaHei UI", 10, "bold"),
                                   bg="white", fg=self.colors["text"])
        exp_frame.pack(fill="x", pady=10)

        tk.Label(exp_frame, text=q["explanation"], font=("Microsoft YaHei UI", 9),
                 fg=self.colors["text"], bg="white", wraplength=750, justify="left",
                 padx=15, pady=10).pack()

    def _prev_question(self):
        """上一题"""
        if self.current_question_index > 0:
            self.current_question_index -= 1
            self.is_showing_answer = self.current_question_index in self.user_answers
            self._show_question()

    def _next_question(self):
        """下一题"""
        self.current_question_index += 1
        self.is_showing_answer = self.current_question_index in self.user_answers
        self._show_question()

    def _show_practice_complete(self):
        """练习完成页面"""
        for widget in self.practice_container.winfo_children():
            widget.destroy()

        complete_frame = tk.Frame(self.practice_container, bg="white")
        complete_frame.pack(expand=True)

        tk.Label(complete_frame, text="🎉", font=("Microsoft YaHei UI", 48),
                 bg="white").pack(pady=20)

        tk.Label(complete_frame, text="练习完成！", font=("Microsoft YaHei UI", 20, "bold"),
                 fg=self.colors["primary"], bg="white").pack(pady=10)

        # 统计
        total = len(self.current_questions)
        correct = sum(1 for i, ans in self.user_answers.items()
                     if self.current_questions[i]["answer"] == ans[0])

        stats_text = f"总题数: {total}\n正确数: {correct}\n正确率: {correct/total*100:.1f}%"
        tk.Label(complete_frame, text=stats_text, font=("Microsoft YaHei UI", 12),
                 fg=self.colors["text"], bg="white", justify="center").pack(pady=20)

        tk.Button(complete_frame, text="重新开始", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["primary"], fg="white", relief="flat",
                 cursor="hand2", padx=30, pady=8, command=self.show_practice).pack(pady=10)

    def _toggle_favorite(self, question, subject):
        """切换收藏状态"""
        q_key = f"{subject}_{question['id']}"
        if q_key in self.favorites:
            self.favorites.remove(q_key)
            messagebox.showinfo("提示", "已取消收藏")
        else:
            self.favorites.append(q_key)
            messagebox.showinfo("提示", "已添加到收藏")
        self.save_data()
        self._show_question()

    def show_wrong_questions(self):
        """显示错题本"""
        self.clear_content()
        self._highlight_nav("题库练习")

        title = ttk.Label(self.content_frame, text="错题本", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        if not self.wrong_questions:
            tk.Label(self.content_frame, text="暂无错题记录，继续保持！📚",
                     font=("Microsoft YaHei UI", 14), fg=self.colors["text"],
                     bg="white").pack(pady=50)
            return

        # 按科目分组显示
        subjects_wrong = {}
        for q in self.wrong_questions:
            subject = q.get("subject", "未知")
            if subject not in subjects_wrong:
                subjects_wrong[subject] = []
            subjects_wrong[subject].append(q)

        for subject, questions in subjects_wrong.items():
            tk.Label(self.content_frame, text=f"{subject} ({len(questions)}题)",
                     font=("Microsoft YaHei UI", 11, "bold"), fg=self.colors["danger"],
                     bg="white", anchor="w").pack(anchor="w", pady=(10, 5))

            for q in questions:
                q_frame = tk.Frame(self.content_frame, bg=self.colors["light"], relief="flat")
                q_frame.pack(fill="x", pady=5)

                tk.Label(q_frame, text=f"题目{q['id']}: {q['question'][:50]}...",
                         font=("Microsoft YaHei UI", 9), fg=self.colors["text"],
                         bg=self.colors["light"], anchor="w", padx=10, pady=8).pack(anchor="w")

                tk.Label(q_frame, text=f"错误时间: {q.get('wrong_time', '未知')}",
                         font=("Microsoft YaHei UI", 8), fg="gray",
                         bg=self.colors["light"], anchor="w", padx=10, pady=(0, 8)).pack(anchor="w")

    def show_favorites(self):
        """显示收藏页面"""
        self.clear_content()
        self._highlight_nav("题库练习")

        title = ttk.Label(self.content_frame, text="我的收藏", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        if not self.favorites:
            tk.Label(self.content_frame, text="暂无收藏题目",
                     font=("Microsoft YaHei UI", 14), fg=self.colors["text"],
                     bg="white").pack(pady=50)
            return

        # 显示收藏的题目
        for q_key in self.favorites:
            parts = q_key.split("_", 1)
            if len(parts) != 2:
                continue
            subject, qid = parts[0], parts[1]

            try:
                qid_int = int(qid)
                q = next((x for x in QUESTIONS.get(subject, []) if x["id"] == qid_int), None)
                if q:
                    q_frame = tk.Frame(self.content_frame, bg=self.colors["light"])
                    q_frame.pack(fill="x", pady=5)
                    tk.Label(q_frame, text=f"【{subject}】{q['question'][:60]}...",
                             font=("Microsoft YaHei UI", 9), fg=self.colors["text"],
                             bg=self.colors["light"], anchor="w", padx=10, pady=8).pack(anchor="w")
            except:
                continue

    def show_notes(self):
        """显示知识点笔记页面"""
        self.clear_content()
        self._highlight_nav("知识点笔记")

        title = ttk.Label(self.content_frame, text="知识点笔记", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        # 左侧：科目列表
        left_frame = tk.Frame(self.content_frame, bg="white")
        left_frame.pack(side="left", fill="y", padx=(0, 20))

        tk.Label(left_frame, text="科目列表", font=("Microsoft YaHei UI", 11, "bold"),
                 fg=self.colors["text"], bg="white").pack(anchor="w", pady=(0, 10))

        self.note_subjects = list(KNOWLEDGE_POINTS.keys())
        for subject in self.note_subjects:
            btn = tk.Button(left_frame, text=subject, font=("Microsoft YaHei UI", 10),
                           bg=self.colors["primary"], fg="white", relief="flat",
                           cursor="hand2", padx=20, pady=8, width=15,
                           command=lambda s=subject: self._show_notes_list(s))
            btn.pack(pady=3)

        # 中间：知识点列表
        self.notes_list_frame = tk.Frame(self.content_frame, bg="white")
        self.notes_list_frame.pack(side="left", fill="y", padx=(0, 20))

        self.notes_list_label = tk.Label(self.notes_list_frame, text="选择科目查看知识点",
                                          font=("Microsoft YaHei UI", 10),
                                          fg=self.colors["text"], bg="white")
        self.notes_list_label.pack(anchor="w", pady=(0, 10))

        self.notes_listbox = tk.Frame(self.notes_list_frame, bg="white")
        self.notes_listbox.pack()

        # 右侧：笔记内容
        self.note_content_frame = tk.Frame(self.content_frame, bg="white")
        self.note_content_frame.pack(side="left", fill="both", expand=True)

        self.note_content_label = tk.Label(self.note_content_frame, text="选择知识点查看详情",
                                            font=("Microsoft YaHei UI", 10),
                                            fg=self.colors["text"], bg="white")
        self.note_content_label.pack(anchor="w", pady=(0, 10))

        self.note_text = scrolledtext.ScrolledText(self.note_content_frame, font=("Microsoft YaHei UI", 10),
                                                    wrap="word", height=25, relief="flat",
                                                    bg=self.colors["light"])
        self.note_text.pack(fill="both", expand=True)

        # 保存笔记按钮
        tk.Button(self.note_content_frame, text="保存笔记", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["success"], fg="white", relief="flat",
                 cursor="hand2", padx=20, pady=8, command=self._save_note).pack(pady=10)

    def _show_notes_list(self, subject):
        """显示知识点列表"""
        self.current_note_subject = subject
        for widget in self.notes_listbox.winfo_children():
            widget.destroy()

        self.notes_list_label.config(text=f"{subject} 知识点")

        points = KNOWLEDGE_POINTS.get(subject, [])
        for i, point in enumerate(points):
            btn = tk.Button(self.notes_listbox, text=point["title"], font=("Microsoft YaHei UI", 9),
                           bg=self.colors["light"], fg=self.colors["text"], relief="flat",
                           cursor="hand2", anchor="w", padx=10, pady=6,
                           command=lambda p=point: self._show_note_content(p))
            btn.pack(fill="x", pady=2)

    def _show_note_content(self, point):
        """显示笔记内容"""
        self.current_point = point
        note_key = f"{self.current_note_subject}_{point['title']}"
        saved_note = self.notes.get(note_key, "")

        self.note_content_label.config(text=f"{point['title']}")

        self.note_text.delete("1.0", "end")
        self.note_text.insert("1.0", f"# {point['title']}\n\n{point['content']}")

        if saved_note:
            self.note_text.insert("end", f"\n\n# 我的笔记\n{saved_note}")

    def _save_note(self):
        """保存笔记"""
        if not hasattr(self, 'current_point'):
            messagebox.showwarning("提示", "请先选择一个知识点")
            return

        note_key = f"{self.current_note_subject}_{self.current_point['title']}"
        # 获取我的笔记部分（排除系统内容）
        content = self.note_text.get("1.0", "end")
        # 简单处理：保存全部内容
        self.notes[note_key] = content
        self.save_data()
        messagebox.showinfo("提示", "笔记已保存")
        self.set_status("笔记已保存")

    def show_progress(self):
        """显示进度管理页面"""
        self.clear_content()
        self._highlight_nav("进度管理")

        title = ttk.Label(self.content_frame, text="学习进度", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        # 总览卡片
        overview_frame = tk.Frame(self.content_frame, bg=self.colors["light"])
        overview_frame.pack(fill="x", pady=(0, 20))

        total_questions = sum(p["total"] for p in self.progress.values())
        completed = sum(p["completed"] for p in self.progress.values())
        correct = sum(p["correct"] for p in self.progress.values())
        accuracy = (correct / completed * 100) if completed > 0 else 0

        tk.Label(overview_frame, text=f"总进度: {completed}/{total_questions} ({completed/total_questions*100:.1f}%)",
                 font=("Microsoft YaHei UI", 12, "bold"), fg=self.colors["primary"],
                 bg=self.colors["light"], padx=20, pady=15).pack(anchor="w")

        # 各科目进度
        for subject, data in self.progress.items():
            p_frame = tk.LabelFrame(self.content_frame, text=subject,
                                    font=("Microsoft YaHei UI", 10, "bold"),
                                    bg="white", fg=self.colors["text"])
            p_frame.pack(fill="x", pady=10)

            # 进度条
            progress_bar = ttk.Progressbar(p_frame, length=400, mode="determinate")
            progress_bar.pack(padx=20, pady=(15, 5))
            bar_value = (data["completed"] / data["total"] * 100) if data["total"] > 0 else 0
            progress_bar["value"] = bar_value

            # 统计信息
            accuracy_rate = (data["correct"] / data["completed"] * 100) if data["completed"] > 0 else 0
            info_text = f"完成: {data['completed']}/{data['total']} | 正确: {data['correct']} | 正确率: {accuracy_rate:.1f}% | 错题: {len(data['wrong'])}"
            tk.Label(p_frame, text=info_text, font=("Microsoft YaHei UI", 9),
                     fg=self.colors["text"], bg="white", padx=20, pady=10).pack(anchor="w")

    def show_memory(self):
        """显示背诵模式页面"""
        self.clear_content()
        self._highlight_nav("背诵模式")

        title = ttk.Label(self.content_frame, text="背诵模式", style="Title.TLabel")
        title.pack(anchor="w", pady=(0, 20))

        # 分类选择
        cat_frame = tk.Frame(self.content_frame, bg="white")
        cat_frame.pack(fill="x", pady=(0, 15))

        tk.Label(cat_frame, text="选择科目:", font=("Microsoft YaHei UI", 10, "bold"),
                 bg="white").pack(side="left", padx=(0, 10))

        categories = ["全部"] + list(set(c["category"] for c in MEMORY_CARDS))
        self.memory_category_var = tk.StringVar(value="全部")

        for cat in categories:
            rb = tk.Radiobutton(cat_frame, text=cat, variable=self.memory_category_var,
                               value=cat, font=("Microsoft YaHei UI", 10),
                               bg="white", command=self._filter_memory_cards)
            rb.pack(side="left", padx=10)

        # 卡片区域
        self.memory_card_frame = tk.Frame(self.content_frame, bg="white")
        self.memory_card_frame.pack(fill="both", expand=True)

        self.memory_index = 0
        self.memory_show_back = False
        self._load_memory_cards()

        # 导航按钮
        nav_btn_frame = tk.Frame(self.content_frame, bg="white")
        nav_btn_frame.pack(fill="x", pady=15)

        tk.Button(nav_btn_frame, text="← 上一张", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["secondary"], fg="white", relief="flat",
                 cursor="hand2", padx=20, pady=8, command=self._prev_memory_card).pack(side="left", padx=5)

        tk.Button(nav_btn_frame, text="显示/隐藏答案", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["warning"], fg="white", relief="flat",
                 cursor="hand2", padx=20, pady=8, command=self._toggle_memory_answer).pack(side="left", padx=5)

        tk.Button(nav_btn_frame, text="下一张 →", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["primary"], fg="white", relief="flat",
                 cursor="hand2", padx=20, pady=8, command=self._next_memory_card).pack(side="left", padx=5)

        tk.Button(nav_btn_frame, text="随机打乱", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["dark"], fg="white", relief="flat",
                 cursor="hand2", padx=20, pady=8, command=self._shuffle_memory_cards).pack(side="right", padx=5)

    def _filter_memory_cards(self):
        """筛选背诵卡片"""
        self.memory_index = 0
        self.memory_show_back = False
        self._load_memory_cards()

    def _load_memory_cards(self):
        """加载背诵卡片"""
        for widget in self.memory_card_frame.winfo_children():
            widget.destroy()

        category = self.memory_category_var.get()
        if category == "全部":
            filtered_cards = MEMORY_CARDS
        else:
            filtered_cards = [c for c in MEMORY_CARDS if c["category"] == category]

        if not filtered_cards:
            tk.Label(self.memory_card_frame, text="该分类暂无卡片",
                     font=("Microsoft YaHei UI", 14), fg=self.colors["text"],
                     bg="white").pack(pady=50)
            return

        if self.memory_index >= len(filtered_cards):
            self.memory_index = 0

        card = filtered_cards[self.memory_index]

        # 卡片容器
        card_container = tk.Frame(self.memory_card_frame, bg=self.colors["primary"],
                                   relief="raised", bd=2)
        card_container.pack(expand=True, pady=30)

        # 卡片内容
        inner = tk.Frame(card_container, bg="white")
        inner.pack(padx=5, pady=5)

        # 标签
        tk.Label(inner, text=f"【{card['category']}】",
                 font=("Microsoft YaHei UI", 9), fg="white",
                 bg=self.colors["primary"], padx=10, pady=3).pack(anchor="w")

        # 序号
        tk.Label(inner, text=f"{self.memory_index + 1}/{len(filtered_cards)}",
                 font=("Microsoft YaHei UI", 9), fg="gray",
                 bg="white", padx=10).pack(anchor="e")

        # 正面
        tk.Label(inner, text="正面", font=("Microsoft YaHei UI", 9, "bold"),
                 fg=self.colors["primary"], bg="white", padx=20, pady=10).pack(anchor="w")

        front_label = tk.Label(inner, text=card["front"], font=("Microsoft YaHei UI", 14, "bold"),
                               fg=self.colors["text"], bg="white", wraplength=600,
                               justify="center", padx=30, pady=20)
        front_label.pack()

        # 背面（答案）
        if self.memory_show_back:
            sep = tk.Frame(inner, height=2, bg=self.colors["light"])
            sep.pack(fill="x", pady=15)

            tk.Label(inner, text="背面（答案）", font=("Microsoft YaHei UI", 9, "bold"),
                     fg=self.colors["success"], bg="white", padx=20, pady=10).pack(anchor="w")

            back_label = tk.Label(inner, text=card["back"], font=("Microsoft YaHei UI", 11),
                                  fg=self.colors["text"], bg=self.colors["light"],
                                  wraplength=600, justify="left", padx=20, pady=15)
            back_label.pack()

    def _toggle_memory_answer(self):
        """切换答案显示"""
        self.memory_show_back = not self.memory_show_back
        self._load_memory_cards()

    def _prev_memory_card(self):
        """上一张卡片"""
        category = self.memory_category_var.get()
        filtered_cards = MEMORY_CARDS if category == "全部" else [c for c in MEMORY_CARDS if c["category"] == category]

        if self.memory_index > 0:
            self.memory_index -= 1
            self.memory_show_back = False
            self._load_memory_cards()

    def _next_memory_card(self):
        """下一张卡片"""
        category = self.memory_category_var.get()
        filtered_cards = MEMORY_CARDS if category == "全部" else [c for c in MEMORY_CARDS if c["category"] == category]

        if self.memory_index < len(filtered_cards) - 1:
            self.memory_index += 1
            self.memory_show_back = False
            self._load_memory_cards()

    def _shuffle_memory_cards(self):
        """随机打乱卡片"""
        global MEMORY_CARDS
        random.shuffle(MEMORY_CARDS)
        self.memory_index = 0
        self.memory_show_back = False
        self._load_memory_cards()

    def _highlight_nav(self, name):
        """高亮导航项"""
        for text, btn in self.nav_buttons.items():
            if text == name:
                btn.config(bg=self.colors["primary"], fg="white")
            else:
                btn.config(bg=self.colors["bg"], fg=self.colors["text"])


def main():
    root = tk.Tk()
    app = LawExamApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
