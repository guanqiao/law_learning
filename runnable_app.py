# -*- coding: utf-8 -*-
"""
2026法考辅助学习助手 - 可运行版本
使用旧版数据文件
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
        self.root.title("2026法考辅助学习助手")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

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

        # 数据路径
        self.data_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app")
        os.makedirs(self.data_dir, exist_ok=True)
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

        # 设置主题
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 16, "bold"), foreground=self.colors["primary"])
        style.configure("Heading.TLabel", font=("Microsoft YaHei UI", 12, "bold"), foreground=self.colors["text"])
        style.configure("Body.TLabel", font=("Microsoft YaHei UI", 10), foreground=self.colors["text"])

    def load_data(self):
        progress_file = os.path.join(self.data_dir, "progress.json")
        notes_file = os.path.join(self.data_dir, "notes.json")
        wrong_file = os.path.join(self.data_dir, "wrong_questions.json")
        fav_file = os.path.join(self.data_dir, "favorites.json")

        self.progress = self._load_json(progress_file, self._init_progress())
        self.notes = self._load_json(notes_file, {})
        self.wrong_questions = self._load_json(wrong_file, [])
        self.favorites = self._load_json(fav_file, [])

    def _load_json(self, filepath, default):
        if not os.path.exists(filepath):
            return default
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return default

    def _init_progress(self):
        progress = {}
        for subject in QUESTIONS.keys():
            progress[subject] = {"total": len(QUESTIONS[subject]), "completed": 0, "correct": 0, "wrong": []}
        return progress

    def save_data(self):
        progress_file = os.path.join(self.data_dir, "progress.json")
        notes_file = os.path.join(self.data_dir, "notes.json")
        wrong_file = os.path.join(self.data_dir, "wrong_questions.json")
        fav_file = os.path.join(self.data_dir, "favorites.json")

        with open(progress_file, "w", encoding="utf-8") as f:
            json.dump(self.progress, f, ensure_ascii=False, indent=2)
        with open(notes_file, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)
        with open(wrong_file, "w", encoding="utf-8") as f:
            json.dump(self.wrong_questions, f, ensure_ascii=False, indent=2)
        with open(fav_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)

    def setup_ui(self):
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

        nav_items = [("题库练习", self.show_practice), ("知识点笔记", self.show_notes),
                     ("进度管理", self.show_progress), ("背诵模式", self.show_memory)]
        self.nav_buttons = {}
        for text, cmd in nav_items:
            btn = tk.Button(nav_frame, text=text, font=("Microsoft YaHei UI", 10),
                           bg=self.colors["bg"], fg=self.colors["text"],
                           relief="flat", cursor="hand2", anchor="w",
                           padx=20, pady=12, command=cmd)
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[text] = btn

        # 统计信息
        stats_frame = tk.Frame(nav_frame, bg=self.colors["bg"])
        stats_frame.pack(side="bottom", pady=10, padx=10)
        self.stats_label = tk.Label(stats_frame, text=self._get_stats_text(),
                                     font=("Microsoft YaHei UI", 8), fg=self.colors["text"],
                                     bg=self.colors["bg"], justify="left", anchor="w")
        self.stats_label.pack(anchor="w")

        # 主内容区域
        self.content_frame = tk.Frame(self.root, bg="white")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.show_practice()

    def _get_stats_text(self):
        total = sum(p["total"] for p in self.progress.values())
        completed = sum(p["completed"] for p in self.progress.values())
        correct = sum(p["correct"] for p in self.progress.values())
        accuracy = (correct / completed * 100) if completed > 0 else 0
        return f"已完成: {completed}/{total}\n正确率: {accuracy:.1f}%\n笔记: {len(self.notes)}篇"

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def set_status(self, text):
        self.status_label.config(text=text)
        self.stats_label.config(text=self._get_stats_text())

    def _highlight_nav(self, name):
        for text, btn in self.nav_buttons.items():
            btn.config(bg=self.colors["primary"] if text == name else self.colors["bg"],
                       fg="white" if text == name else self.colors["text"])

    def show_practice(self):
        self.clear_content()
        self._highlight_nav("题库练习")

        ttk.Label(self.content_frame, text="题库练习", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        # 科目选择
        subject_frame = tk.Frame(self.content_frame, bg="white")
        subject_frame.pack(fill="x", pady=(0, 15))
        subjects = list(QUESTIONS.keys())
        self.subject_var = tk.StringVar(value=subjects[0])
        for subject in subjects:
            rb = tk.Radiobutton(subject_frame, text=subject, variable=self.subject_var,
                               value=subject, font=("Microsoft YaHei UI", 10),
                               bg="white", command=self._load_practice)
            rb.pack(side="left", padx=10)

        # 快捷功能
        quick_frame = tk.Frame(self.content_frame, bg="white")
        quick_frame.pack(fill="x", pady=(0, 15))
        tk.Button(quick_frame, text="查看错题本", font=("Microsoft YaHei UI", 9),
                  bg=self.colors["danger"], fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self.show_wrong).pack(side="left", padx=5)
        tk.Button(quick_frame, text="查看收藏", font=("Microsoft YaHei UI", 9),
                  bg=self.colors["warning"], fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self.show_favorites).pack(side="left", padx=5)

        self.practice_container = tk.Frame(self.content_frame, bg="white")
        self.practice_container.pack(fill="both", expand=True)
        self._load_practice()

    def _load_practice(self):
        self.current_subject = self.subject_var.get()
        self.current_questions = QUESTIONS[self.current_subject].copy()
        self.current_question_index = 0
        self.user_answers = {}
        self.selected_options = {}
        self.is_showing_answer = False
        self._show_question()

    def _show_question(self):
        for widget in self.practice_container.winfo_children():
            widget.destroy()

        if self.current_question_index >= len(self.current_questions):
            self._show_complete()
            return

        q = self.current_questions[self.current_question_index]

        # 信息栏
        info_frame = tk.Frame(self.practice_container, bg=self.colors["light"])
        info_frame.pack(fill="x", pady=(0, 15))
        tk.Label(info_frame, text=f"科目: {self.current_subject} | 题型: {q['type']} | 进度: {self.current_question_index + 1}/{len(self.current_questions)}",
                 font=("Microsoft YaHei UI", 9), bg=self.colors["light"]).pack(side="left", padx=10, pady=8)

        # 收藏按钮
        q_key = f"{self.current_subject}_{q['id']}"
        is_fav = q_key in self.favorites
        fav_btn = tk.Button(info_frame, text="★ 已收藏" if is_fav else "☆ 收藏",
                           font=("Microsoft YaHei UI", 9), bg=self.colors["warning"] if is_fav else self.colors["light"],
                           fg="white" if is_fav else self.colors["warning"], relief="flat",
                           cursor="hand2", padx=10, command=lambda: self._toggle_fav(q, self.current_subject))
        fav_btn.pack(side="right", padx=10, pady=5)

        # 题目
        tk.Label(self.practice_container, text=f"第{self.current_question_index + 1}题",
                 font=("Microsoft YaHei UI", 11, "bold"), fg=self.colors["primary"], bg="white").pack(anchor="w", pady=(0, 10))
        tk.Label(self.practice_container, text=q["question"], font=("Microsoft YaHei UI", 10),
                 fg=self.colors["text"], bg="white", wraplength=800, justify="left").pack(anchor="w")

        # 选项
        self.option_vars = {}
        for opt in q["options"]:
            var = tk.StringVar(value="")
            self.option_vars[opt] = var
            is_selected = opt in self.selected_options.get(self.current_question_index, [])
            
            fg = self.colors["text"]
            font = ("Microsoft YaHei UI", 10)
            if self.is_showing_answer:
                if q["answer"] == opt:
                    fg = self.colors["success"]
                    font = ("Microsoft YaHei UI", 10, "bold")
                elif opt in self.user_answers.get(self.current_question_index, []) and q["answer"] != opt:
                    fg = self.colors["danger"]

            rb = tk.Radiobutton(self.practice_container, text=opt, variable=var, value=opt,
                               font=font, fg=fg, bg="white", anchor="w", padx=20, pady=8,
                               command=lambda o=opt: self.selected_options.update({self.current_question_index: [o]}))
            rb.pack(fill="x", pady=2)

        # 解析
        if self.is_showing_answer:
            exp_frame = tk.LabelFrame(self.practice_container, text="答案解析",
                                     font=("Microsoft YaHei UI", 10, "bold"), bg="white", fg=self.colors["text"])
            exp_frame.pack(fill="x", pady=15)
            tk.Label(exp_frame, text=f"正确答案: {q['answer']}", font=("Microsoft YaHei UI", 10, "bold"),
                     fg=self.colors["success"], bg="white").pack(anchor="w", padx=15, pady=(10, 5))
            tk.Label(exp_frame, text=q["explanation"], font=("Microsoft YaHei UI", 9),
                     fg=self.colors["text"], bg="white", wraplength=750, justify="left", padx=15, pady=(0, 15)).pack()

        # 按钮
        btn_frame = tk.Frame(self.practice_container, bg="white")
        btn_frame.pack(fill="x", pady=15)

        if not self.is_showing_answer:
            tk.Button(btn_frame, text="提交答案", font=("Microsoft YaHei UI", 10),
                     bg=self.colors["primary"], fg="white", relief="flat", cursor="hand2",
                     padx=30, pady=8, command=self._submit_answer).pack(side="left", padx=5)
        else:
            if self.current_question_index > 0:
                tk.Button(btn_frame, text="上一题", font=("Microsoft YaHei UI", 10),
                         bg=self.colors["secondary"], fg="white", relief="flat", cursor="hand2",
                         padx=20, pady=8, command=self._prev_question).pack(side="left", padx=5)
            tk.Button(btn_frame, text="下一题", font=("Microsoft YaHei UI", 10),
                     bg=self.colors["primary"], fg="white", relief="flat", cursor="hand2",
                     padx=20, pady=8, command=self._next_question).pack(side="left", padx=5)

    def _submit_answer(self):
        if self.current_question_index not in self.selected_options:
            messagebox.showwarning("提示", "请先选择答案")
            return

        q = self.current_questions[self.current_question_index]
        user_answer = self.selected_options[self.current_question_index][0]
        is_correct = user_answer == q["answer"]

        self.user_answers[self.current_question_index] = [user_answer]

        # 更新进度
        self.progress[self.current_subject]["completed"] += 1
        if is_correct:
            self.progress[self.current_subject]["correct"] += 1
        else:
            if q["id"] not in self.progress[self.current_subject]["wrong"]:
                self.progress[self.current_subject]["wrong"].append(q["id"])
            # 添加错题
            q_key = f"{self.current_subject}_{q['id']}"
            exists = any(f"{w.get('subject', '')}_{w.get('id', 0)}" == q_key for w in self.wrong_questions)
            if not exists:
                self.wrong_questions.append({**q, "subject": self.current_subject})

        self.is_showing_answer = True
        self.save_data()
        self._show_question()
        self.set_status("回答正确！" if is_correct else "回答错误")

    def _prev_question(self):
        if self.current_question_index > 0:
            self.current_question_index -= 1
            self.is_showing_answer = self.current_question_index in self.user_answers
            self._show_question()

    def _next_question(self):
        self.current_question_index += 1
        self.is_showing_answer = self.current_question_index in self.user_answers
        self._show_question()

    def _show_complete(self):
        for widget in self.practice_container.winfo_children():
            widget.destroy()

        complete_frame = tk.Frame(self.practice_container, bg="white")
        complete_frame.pack(expand=True)
        tk.Label(complete_frame, text="🎉", font=("Microsoft YaHei UI", 48), bg="white").pack(pady=20)
        tk.Label(complete_frame, text="练习完成！", font=("Microsoft YaHei UI", 20, "bold"),
                 fg=self.colors["primary"], bg="white").pack(pady=10)

        total = len(self.current_questions)
        correct = sum(1 for i, ans in self.user_answers.items() if self.current_questions[i]["answer"] == ans[0])
        stats = f"总题数: {total}\n正确数: {correct}\n正确率: {correct/total*100:.1f}%"
        tk.Label(complete_frame, text=stats, font=("Microsoft YaHei UI", 12),
                 fg=self.colors["text"], bg="white", justify="center").pack(pady=20)
        tk.Button(complete_frame, text="重新开始", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["primary"], fg="white", relief="flat", cursor="hand2",
                 padx=30, pady=8, command=self.show_practice).pack(pady=10)

    def _toggle_fav(self, q, subject):
        q_key = f"{subject}_{q['id']}"
        if q_key in self.favorites:
            self.favorites.remove(q_key)
        else:
            self.favorites.append(q_key)
        self.save_data()
        self._show_question()

    def show_wrong(self):
        self.clear_content()
        self._highlight_nav("题库练习")
        ttk.Label(self.content_frame, text="错题本", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        if not self.wrong_questions:
            tk.Label(self.content_frame, text="暂无错题记录！", font=("Microsoft YaHei UI", 14),
                     fg=self.colors["text"], bg="white").pack(pady=50)
            return

        for wq in self.wrong_questions:
            frame = tk.Frame(self.content_frame, bg=self.colors["light"])
            frame.pack(fill="x", pady=5)
            tk.Label(frame, text=f"{wq.get('subject', '')}: {wq['question'][:50]}...",
                     font=("Microsoft YaHei UI", 9), fg=self.colors["text"], bg=self.colors["light"],
                     anchor="w", padx=10, pady=8).pack()

    def show_favorites(self):
        self.clear_content()
        self._highlight_nav("题库练习")
        ttk.Label(self.content_frame, text="我的收藏", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        if not self.favorites:
            tk.Label(self.content_frame, text="暂无收藏", font=("Microsoft YaHei UI", 14),
                     fg=self.colors["text"], bg="white").pack(pady=50)
            return

        for fav in self.favorites:
            parts = fav.split("_")
            if len(parts) == 2:
                subject, qid = parts[0], int(parts[1])
                q = next((x for x in QUESTIONS.get(subject, []) if x["id"] == qid), None)
                if q:
                    frame = tk.Frame(self.content_frame, bg=self.colors["light"])
                    frame.pack(fill="x", pady=5)
                    tk.Label(frame, text=f"【{subject}】{q['question'][:60]}...",
                             font=("Microsoft YaHei UI", 9), fg=self.colors["text"],
                             bg=self.colors["light"], anchor="w", padx=10, pady=8).pack()

    def show_notes(self):
        self.clear_content()
        self._highlight_nav("知识点笔记")
        ttk.Label(self.content_frame, text="知识点笔记", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        # 科目选择
        left_frame = tk.Frame(self.content_frame, bg="white")
        left_frame.pack(side="left", fill="y")
        for subject in KNOWLEDGE_POINTS.keys():
            btn = tk.Button(left_frame, text=subject, font=("Microsoft YaHei UI", 10),
                           bg=self.colors["primary"], fg="white", relief="flat",
                           cursor="hand2", padx=20, pady=8, width=15,
                           command=lambda s=subject: self._show_kp_list(s))
            btn.pack(pady=3)

        # 内容区
        self.note_content = tk.Frame(self.content_frame, bg="white")
        self.note_content.pack(side="left", fill="both", expand=True)
        tk.Label(self.note_content, text="选择科目查看知识点", font=("Microsoft YaHei UI", 10),
                 fg=self.colors["text"], bg="white").pack(pady=50)

    def _show_kp_list(self, subject):
        for widget in self.note_content.winfo_children():
            widget.destroy()

        points = KNOWLEDGE_POINTS.get(subject, [])
        for point in points:
            btn = tk.Button(self.note_content, text=point["title"], font=("Microsoft YaHei UI", 9),
                           bg=self.colors["light"], fg=self.colors["text"], relief="flat",
                           cursor="hand2", anchor="w", padx=10, pady=6,
                           command=lambda p=point: self._show_kp_content(p))
            btn.pack(fill="x", pady=2)

    def _show_kp_content(self, point):
        for widget in self.note_content.winfo_children():
            widget.destroy()

        tk.Label(self.note_content, text=point["title"], font=("Microsoft YaHei UI", 14, "bold"),
                 fg=self.colors["primary"], bg="white").pack(anchor="w", pady=(0, 10))
        text = scrolledtext.ScrolledText(self.note_content, font=("Microsoft YaHei UI", 10),
                                         wrap="word", height=20, relief="flat", bg=self.colors["light"])
        text.insert("1.0", f"{point['content']}\n\n要点:\n")
        for i, kp in enumerate(point.get("key_points", []), 1):
            text.insert("end", f"{i}. {kp}\n")
        text.pack(fill="both", expand=True)

        tk.Button(self.note_content, text="保存笔记", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["success"], fg="white", relief="flat", cursor="hand2",
                 padx=20, pady=8).pack(pady=10)

    def show_progress(self):
        self.clear_content()
        self._highlight_nav("进度管理")
        ttk.Label(self.content_frame, text="学习进度", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        # 总体统计
        overview = tk.Frame(self.content_frame, bg=self.colors["light"])
        overview.pack(fill="x", pady=(0, 20))
        total = sum(p["total"] for p in self.progress.values())
        completed = sum(p["completed"] for p in self.progress.values())
        correct = sum(p["correct"] for p in self.progress.values())
        accuracy = (correct / completed * 100) if completed > 0 else 0
        tk.Label(overview, text=f"总进度: {completed}/{total} ({completed/total*100:.1f}%)",
                 font=("Microsoft YaHei UI", 12, "bold"), fg=self.colors["primary"],
                 bg=self.colors["light"], padx=20, pady=15).pack(anchor="w")

        # 各科目进度
        for subject, data in self.progress.items():
            frame = tk.LabelFrame(self.content_frame, text=subject, font=("Microsoft YaHei UI", 10, "bold"),
                                  bg="white", fg=self.colors["text"])
            frame.pack(fill="x", pady=10)

            bar = ttk.Progressbar(frame, length=400, mode="determinate")
            bar.pack(padx=20, pady=(15, 5))
            bar["value"] = (data["completed"] / data["total"] * 100) if data["total"] > 0 else 0

            acc_rate = (data["correct"] / data["completed"] * 100) if data["completed"] > 0 else 0
            tk.Label(frame, text=f"完成: {data['completed']}/{data['total']} | 正确: {data['correct']} | 正确率: {acc_rate:.1f}% | 错题: {len(data['wrong'])}",
                     font=("Microsoft YaHei UI", 9), fg=self.colors["text"], bg="white",
                     padx=20, pady=10).pack(anchor="w")

    def show_memory(self):
        self.clear_content()
        self._highlight_nav("背诵模式")
        ttk.Label(self.content_frame, text="背诵模式", style="Title.TLabel").pack(anchor="w", pady=(0, 20))

        # 分类选择
        cat_frame = tk.Frame(self.content_frame, bg="white")
        cat_frame.pack(fill="x", pady=(0, 15))
        cats = ["全部"] + list(set(c["category"] for c in MEMORY_CARDS))
        self.memory_cat_var = tk.StringVar(value="全部")
        for cat in cats:
            rb = tk.Radiobutton(cat_frame, text=cat, variable=self.memory_cat_var,
                               value=cat, font=("Microsoft YaHei UI", 10), bg="white",
                               command=self._load_memory)
            rb.pack(side="left", padx=10)

        # 卡片区域
        self.memory_card_frame = tk.Frame(self.content_frame, bg="white")
        self.memory_card_frame.pack(fill="both", expand=True)

        self.memory_index = 0
        self.memory_show_back = False
        self._load_memory()

        # 导航按钮
        btn_frame = tk.Frame(self.content_frame, bg="white")
        btn_frame.pack(fill="x", pady=15)
        tk.Button(btn_frame, text="← 上一张", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["secondary"], fg="white", relief="flat", cursor="hand2",
                 padx=20, pady=8, command=self._prev_memory).pack(side="left", padx=5)
        tk.Button(btn_frame, text="显示答案", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["warning"], fg="white", relief="flat", cursor="hand2",
                 padx=20, pady=8, command=self._toggle_memory).pack(side="left", padx=5)
        tk.Button(btn_frame, text="下一张 →", font=("Microsoft YaHei UI", 10),
                 bg=self.colors["primary"], fg="white", relief="flat", cursor="hand2",
                 padx=20, pady=8, command=self._next_memory).pack(side="left", padx=5)

    def _load_memory(self):
        for widget in self.memory_card_frame.winfo_children():
            widget.destroy()

        cat = self.memory_cat_var.get()
        cards = MEMORY_CARDS if cat == "全部" else [c for c in MEMORY_CARDS if c["category"] == cat]

        if not cards:
            tk.Label(self.memory_card_frame, text="暂无卡片", font=("Microsoft YaHei UI", 14),
                     fg=self.colors["text"], bg="white").pack(pady=50)
            return

        card = cards[self.memory_index]
        container = tk.Frame(self.memory_card_frame, bg=self.colors["primary"], relief="raised", bd=2)
        container.pack(expand=True, pady=30)
        inner = tk.Frame(container, bg="white")
        inner.pack(padx=5, pady=5)

        tk.Label(inner, text=f"【{card['category']}】", font=("Microsoft YaHei UI", 9),
                 fg="white", bg=self.colors["primary"], padx=10, pady=3).pack(anchor="w")
        tk.Label(inner, text=f"{self.memory_index + 1}/{len(cards)}", font=("Microsoft YaHei UI", 9),
                 fg="gray", bg="white", padx=10).pack(anchor="e")

        tk.Label(inner, text="正面", font=("Microsoft YaHei UI", 9, "bold"),
                 fg=self.colors["primary"], bg="white", padx=20, pady=10).pack(anchor="w")
        tk.Label(inner, text=card["front"], font=("Microsoft YaHei UI", 14, "bold"),
                 fg=self.colors["text"], bg="white", wraplength=600, justify="center",
                 padx=30, pady=20).pack()

        if self.memory_show_back:
            sep = tk.Frame(inner, height=2, bg=self.colors["light"])
            sep.pack(fill="x", pady=15)
            tk.Label(inner, text="背面（答案）", font=("Microsoft YaHei UI", 9, "bold"),
                     fg=self.colors["success"], bg="white", padx=20, pady=10).pack(anchor="w")
            text = scrolledtext.ScrolledText(inner, font=("Microsoft YaHei UI", 11),
                                             wrap="word", height=10, relief="flat",
                                             bg=self.colors["light"])
            text.insert("1.0", card["back"])
            text.pack(padx=20, pady=15)

    def _toggle_memory(self):
        self.memory_show_back = not self.memory_show_back
        self._load_memory()

    def _prev_memory(self):
        cat = self.memory_cat_var.get()
        cards = MEMORY_CARDS if cat == "全部" else [c for c in MEMORY_CARDS if c["category"] == cat]
        if self.memory_index > 0:
            self.memory_index -= 1
            self.memory_show_back = False
            self._load_memory()

    def _next_memory(self):
        cat = self.memory_cat_var.get()
        cards = MEMORY_CARDS if cat == "全部" else [c for c in MEMORY_CARDS if c["category"] == cat]
        if self.memory_index < len(cards) - 1:
            self.memory_index += 1
            self.memory_show_back = False
            self._load_memory()


def main():
    root = tk.Tk()
    app = LawExamApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()