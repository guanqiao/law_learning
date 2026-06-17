# 知识点笔记页面
"""
NotesPage: 提供三栏布局的知识点浏览与笔记编辑页面
- 左栏: 8 大科目列表
- 中栏: 当前科目下的知识点列表
- 右栏: 选中知识点详情与笔记编辑
"""

import tkinter as tk
from tkinter import scrolledtext
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class NotesPage(BasePage):
    """知识点笔记页面"""

    def __init__(self, parent, data_manager=None, progress_manager=None,
                 app_state=None, on_status_update=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

        self.current_subject = None
        self.current_kp = None
        self.search_keyword = ""

        self.subject_buttons = {}
        self.kp_list_frame = None
        self.kp_listbox = None

        self.detail_title_label = None
        self.detail_law_label = None
        self.detail_content_text = None
        self.detail_points_text = None
        self.note_text = None

    # -------- 构建 --------

    def build(self):
        self._build_header()
        self._build_body()
        self._refresh_by_keyword()
        self.set_status("就绪 - 请选择左侧科目开始学习")

    def _build_header(self):
        header = tk.Frame(self.frame, bg=COLORS["bg_content"])
        header.pack(fill="x", pady=(0, 15))

        title_frame = tk.Frame(header, bg=COLORS["bg_content"])
        title_frame.pack(side="left", anchor="w")

        self.create_title(title_frame, "知识点笔记",
                          subtitle="浏览各大科目核心知识点，记录属于你自己的学习笔记")

        search_frame = tk.Frame(header, bg=COLORS["bg_content"])
        search_frame.pack(side="right", anchor="e")

        tk.Label(search_frame, text="关键词:", font=FONT_BODY,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).pack(side="left", padx=(0, 5))

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=FONT_BODY, width=24, relief="solid",
                                bg=COLORS["white"], fg=COLORS["text_main"])
        search_entry.pack(side="left")
        search_entry.bind("<Return>", lambda e: self._on_search())
        search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        search_btn = self.create_button(search_frame, "搜索", command=self._on_search, style="primary")
        search_btn.pack(side="left", padx=(8, 0))

    def _build_body(self):
        body = tk.Frame(self.frame, bg=COLORS["bg_content"])
        body.pack(fill="both", expand=True)

        body.columnconfigure(0, weight=0, minsize=140)
        body.columnconfigure(1, weight=0, minsize=220)
        body.columnconfigure(2, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_left_panel(body)
        self._build_middle_panel(body)
        self._build_right_panel(body)

    def _build_left_panel(self, parent):
        left = tk.Frame(parent, bg=COLORS["bg_nav"], highlightthickness=1,
                        highlightbackground=COLORS["border_light"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(left, text="科目", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_nav"]).pack(
            anchor="w", padx=12, pady=(10, 6))

        sep = tk.Frame(left, height=1, bg=COLORS["border_light"])
        sep.pack(fill="x", padx=12)

        list_frame = tk.Frame(left, bg=COLORS["bg_nav"])
        list_frame.pack(fill="both", expand=True, padx=6, pady=6)

        subjects = self.data_manager.get_knowledge_point_subjects() if self.data_manager else []
        for subject in subjects:
            btn = tk.Button(list_frame, text=subject, font=FONT_BODY,
                            bg=COLORS["bg_nav"], fg=COLORS["text_main"],
                            activebackground=COLORS["primary_light"],
                            activeforeground=COLORS["white"],
                            relief="flat", cursor="hand2",
                            anchor="w", padx=10, pady=8, borderwidth=0,
                            command=lambda s=subject: self._select_subject(s))
            btn.pack(fill="x", pady=2)
            self.subject_buttons[subject] = btn

    def _build_middle_panel(self, parent):
        middle = tk.Frame(parent, bg=COLORS["bg_nav"], highlightthickness=1,
                          highlightbackground=COLORS["border_light"])
        middle.grid(row=0, column=1, sticky="nsew", padx=(0, 8))

        tk.Label(middle, text="知识点列表", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_nav"]).pack(
            anchor="w", padx=12, pady=(10, 6))

        sep = tk.Frame(middle, height=1, bg=COLORS["border_light"])
        sep.pack(fill="x", padx=12)

        self.kp_count_label = tk.Label(middle, text="", font=FONT_SMALL,
                                       fg=COLORS["text_secondary"], bg=COLORS["bg_nav"])
        self.kp_count_label.pack(anchor="w", padx=12, pady=(4, 4))

        self.kp_list_frame = tk.Frame(middle, bg=COLORS["white"])
        self.kp_list_frame.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        self.kp_listbox = tk.Listbox(self.kp_list_frame, font=FONT_BODY,
                                     fg=COLORS["text_main"], bg=COLORS["white"],
                                     selectbackground=COLORS["primary"],
                                     selectforeground=COLORS["white"],
                                     activestyle="none", relief="flat",
                                     highlightthickness=0, borderwidth=0)
        self.kp_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(self.kp_list_frame, command=self.kp_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.kp_listbox.config(yscrollcommand=scrollbar.set)

        self.kp_listbox.bind("<<ListboxSelect>>", self._on_kp_selected)

    def _build_right_panel(self, parent):
        right = tk.Frame(parent, bg=COLORS["bg_content"], highlightthickness=1,
                         highlightbackground=COLORS["border_light"])
        right.grid(row=0, column=2, sticky="nsew")

        container = tk.Frame(right, bg=COLORS["bg_content"])
        container.pack(fill="both", expand=True, padx=15, pady=12)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=2)
        container.rowconfigure(3, weight=1)
        container.rowconfigure(5, weight=2)

        self.detail_title_label = tk.Label(container, text="请选择知识点", font=FONT_TITLE,
                                           fg=COLORS["primary"], bg=COLORS["bg_content"],
                                           anchor="w", justify="left")
        self.detail_title_label.grid(row=0, column=0, sticky="ew")

        self.detail_law_label = tk.Label(container, text="", font=FONT_BODY,
                                         fg=COLORS["info"], bg=COLORS["bg_content"],
                                         anchor="w", justify="left", wraplength=0)
        self.detail_law_label.grid(row=1, column=0, sticky="ew", pady=(4, 8))

        tk.Label(container, text="内容详情", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).grid(
            row=2, column=0, sticky="w", pady=(0, 4))

        self.detail_content_text = scrolledtext.ScrolledText(
            container, font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["light"],
            wrap="word", relief="solid", borderwidth=1, height=8, padx=8, pady=6,
            state="disabled")
        self.detail_content_text.grid(row=2, column=0, sticky="nsew", pady=(20, 4))

        tk.Label(container, text="要点", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).grid(
            row=3, column=0, sticky="w", pady=(8, 4))

        self.detail_points_text = tk.Text(
            container, font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["light"],
            wrap="word", relief="solid", borderwidth=1, height=5, padx=8, pady=6,
            state="disabled")
        self.detail_points_text.grid(row=3, column=0, sticky="nsew", pady=(20, 8))

        note_head = tk.Frame(container, bg=COLORS["bg_content"])
        note_head.grid(row=4, column=0, sticky="ew", pady=(8, 4))
        note_head.columnconfigure(0, weight=1)

        tk.Label(note_head, text="我的笔记", font=FONT_HEADING,
                 fg=COLORS["text_main"], bg=COLORS["bg_content"]).grid(
            row=0, column=0, sticky="w")

        save_btn = self.create_button(note_head, "保存笔记", command=self._save_current_note, style="success")
        save_btn.grid(row=0, column=1, sticky="e")

        self.note_text = scrolledtext.ScrolledText(
            container, font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["white"],
            wrap="word", relief="solid", borderwidth=1, height=8, padx=8, pady=6)
        self.note_text.grid(row=5, column=0, sticky="nsew")

    # -------- 交互 --------

    def _on_search(self):
        self.search_keyword = self.search_var.get().strip()
        self._refresh_by_keyword()

    def _refresh_by_keyword(self):
        keyword = self.search_keyword

        available_subjects = list(self.subject_buttons.keys())

        if keyword:
            matched = self.data_manager.search_knowledge_points(keyword) if self.data_manager else []
            subjects_with_match = sorted({kp["subject"] for kp in matched if kp.get("subject") in available_subjects})
            for subject, btn in self.subject_buttons.items():
                if subject in subjects_with_match:
                    btn.config(fg=COLORS["primary"])
                else:
                    btn.config(fg=COLORS["text_muted"])
            if self.current_subject not in subjects_with_match and subjects_with_match:
                self._select_subject(subjects_with_match[0], load_first_kp=True)
            elif not self.current_subject and available_subjects:
                self._select_subject(available_subjects[0], load_first_kp=True)
            else:
                self._refresh_kp_list()
            self.set_status(f"关键词 '{keyword}' 匹配到 {len(matched)} 个知识点")
        else:
            for subject, btn in self.subject_buttons.items():
                btn.config(fg=COLORS["text_main"])
            if not self.current_subject and available_subjects:
                self._select_subject(available_subjects[0], load_first_kp=True)
            else:
                self._refresh_kp_list()
            self.set_status("已显示全部知识点")

    def _select_subject(self, subject, load_first_kp=True):
        self.current_subject = subject

        for subj, btn in self.subject_buttons.items():
            if subj == subject:
                btn.config(bg=COLORS["primary"], fg=COLORS["white"])
            else:
                kws = self.search_keyword
                if kws:
                    btn.config(bg=COLORS["bg_nav"], fg=COLORS["primary"])
                else:
                    btn.config(bg=COLORS["bg_nav"], fg=COLORS["text_main"])

        self._refresh_kp_list(load_first_kp=load_first_kp)

    def _refresh_kp_list(self, load_first_kp=True):
        if not self.kp_listbox:
            return

        self.kp_listbox.delete(0, "end")

        all_kps = self.data_manager.get_knowledge_points(self.current_subject) if self.data_manager else []

        keyword = self.search_keyword
        if keyword:
            kw = keyword.lower()
            filtered = []
            for kp in all_kps:
                if (kw in kp.get("title", "").lower() or
                        kw in kp.get("content", "").lower() or
                        kw in kp.get("subject", "").lower()):
                    filtered.append(kp)
        else:
            filtered = all_kps

        self._current_kp_list = filtered

        for kp in filtered:
            self.kp_listbox.insert("end", kp.get("title", "(未命名)"))

        if filtered:
            self.kp_count_label.config(text=f"共 {len(filtered)} 个知识点")
        else:
            self.kp_count_label.config(text="无匹配知识点")

        if load_first_kp and filtered:
            self.kp_listbox.selection_clear(0, "end")
            self.kp_listbox.selection_set(0)
            self.kp_listbox.activate(0)
            self._load_kp(filtered[0])
        else:
            self._load_kp(None)

    def _on_kp_selected(self, event=None):
        if not self.kp_listbox:
            return
        sel = self.kp_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        kp_list = getattr(self, "_current_kp_list", [])
        if 0 <= idx < len(kp_list):
            self._load_kp(kp_list[idx])

    def _load_kp(self, kp):
        self.current_kp = kp

        if kp is None:
            self.detail_title_label.config(text="请选择知识点")
            self.detail_law_label.config(text="")
            self._set_text_readonly(self.detail_content_text, "")
            self._set_text_readonly(self.detail_points_text, "")
            self.note_text.delete("1.0", "end")
            return

        title = kp.get("title", "")
        subject = kp.get("subject", "")
        content = kp.get("content", "")
        key_points = kp.get("key_points") or []
        related_law = kp.get("related_law", "")

        self.detail_title_label.config(text=title)

        if related_law:
            self.detail_law_label.config(text=f"关联法条: {related_law}")
        else:
            self.detail_law_label.config(text="")

        self._set_text_readonly(self.detail_content_text, content)

        if key_points:
            points_text = "\n".join(f"• {p}" for p in key_points)
        else:
            points_text = "暂无要点"
        self._set_text_readonly(self.detail_points_text, points_text)

        note_key = f"{subject}_{title}"
        saved = self.progress_manager.get_note(note_key) if self.progress_manager else ""
        self.note_text.delete("1.0", "end")
        if saved:
            self.note_text.insert("1.0", saved)

        self.set_status(f"已加载知识点: {subject} - {title}")

    def _set_text_readonly(self, text_widget, content):
        if text_widget is None:
            return
        text_widget.config(state="normal")
        text_widget.delete("1.0", "end")
        if content:
            text_widget.insert("1.0", content)
        text_widget.config(state="disabled")

    def _save_current_note(self):
        if not self.current_kp:
            self.set_status("请先选择一个知识点")
            return
        title = self.current_kp.get("title", "")
        subject = self.current_kp.get("subject", "")
        note_key = f"{subject}_{title}"
        content = self.note_text.get("1.0", "end").strip()

        if not self.progress_manager:
            self.set_status("进度管理器不可用")
            return

        ok = self.progress_manager.save_note(note_key, content)
        if ok:
            self.set_status(f"笔记已保存 ({note_key})")
        else:
            self.set_status("笔记保存失败")

    def refresh(self):
        """刷新页面，检查是否有指定的知识点需要定位"""
        target_kp = None
        if self.app_state and self.app_state.current_knowledge_point:
            target_kp = self.app_state.current_knowledge_point
            self.app_state.set_current_knowledge_point(None)
        
        if target_kp:
            self._locate_knowledge_point(target_kp)
        else:
            self._refresh_by_keyword()

    def _locate_knowledge_point(self, kp_name):
        """定位到指定的知识点"""
        all_kps = self.data_manager.get_knowledge_points() if self.data_manager else []
        
        target_kp = None
        target_subject = None
        
        for kp in all_kps:
            if kp.get("title") == kp_name:
                target_kp = kp
                target_subject = kp.get("subject")
                break
        
        if target_kp and target_subject:
            self._select_subject(target_subject, load_first_kp=False)
            
            idx = None
            for i, kp in enumerate(getattr(self, "_current_kp_list", [])):
                if kp.get("title") == kp_name:
                    idx = i
                    break
            
            if idx is not None:
                self.kp_listbox.selection_clear(0, "end")
                self.kp_listbox.selection_set(idx)
                self.kp_listbox.activate(idx)
                self.kp_listbox.see(idx)
                self._load_kp(target_kp)
                self.set_status(f"已定位到知识点: {kp_name}")
            else:
                self._load_kp(target_kp)
                self.set_status(f"知识点 {kp_name} 已加载")
        else:
            self._refresh_by_keyword()
            self.set_status(f"未找到知识点: {kp_name}")
