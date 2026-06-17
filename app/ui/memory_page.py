import tkinter as tk
from tkinter import scrolledtext
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY


class MemoryPage(BasePage):
    """背诵模式页面"""

    def __init__(self, parent, data_manager, progress_manager, app_state, on_status_update):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)

        self.current_category = "全部"
        self.current_cards = []
        self.current_index = 0
        self.is_back_shown = False

    def build(self):
        """构建页面"""
        self.create_title(self.frame, "背诵模式", "选择分类后查看卡片，点击查看答案进行记忆检查")

        # 分类选择
        category_frame = tk.Frame(self.frame, bg=COLORS["bg_content"])
        category_frame.pack(fill="x", pady=(0, 15))

        tk.Label(category_frame, text="选择分类: ", font=FONT_BODY,
                 bg=COLORS["bg_content"]).pack(side="left")

        self.category_var = tk.StringVar()
        self._build_category_radios(category_frame)

        # 卡片展示区
        self.card_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        self.card_container.pack(fill="both", expand=True, pady=10)

        # 加载初始数据
        self._on_category_change()

        self._content_built = True

    def _build_category_radios(self, parent):
        """构建分类单选按钮"""
        for w in parent.winfo_children():
            if isinstance(w, tk.Radiobutton):
                w.destroy()

        all_cards = self.data_manager.get_memory_cards()
        categories = set()
        for c in all_cards:
            if c.get("category"):
                categories.add(c["category"])
        categories = sorted(list(categories))
        all_categories = ["全部"] + categories

        for cat in all_categories:
            rb = tk.Radiobutton(parent, text=cat, variable=self.category_var,
                                value=cat, font=FONT_BODY, bg=COLORS["bg_content"],
                                command=self._on_category_change)
            rb.pack(side="left", padx=8)

        self.category_var.set("全部")

    def _on_category_change(self):
        """切换分类"""
        self.current_category = self.category_var.get()
        if self.current_category == "全部":
            self.current_cards = self.data_manager.get_memory_cards()
        else:
            self.current_cards = self.data_manager.get_memory_cards(self.current_category)
        self.current_index = 0
        self.is_back_shown = False
        self._render_card()
        self.set_status(f"{self.current_category} - 共 {len(self.current_cards)} 张卡片")

    def _render_card(self):
        """渲染当前卡片"""
        for w in self.card_container.winfo_children():
            w.destroy()

        if not self.current_cards:
            self._render_empty()
            return

        if self.current_index >= len(self.current_cards):
            self.current_index = 0

        card = self.current_cards[self.current_index]

        # 大卡片容器
        card_frame = tk.Frame(self.card_container, bg=COLORS["primary"], bd=2, relief="solid")
        card_frame.pack(fill="both", expand=True, padx=40, pady=20)

        # 内部容器（带内边距）
        inner_pad = tk.Frame(card_frame, bg=COLORS["bg_content"])
        inner_pad.pack(fill="both", expand=True, padx=2, pady=2)

        # 卡片顶部: 科目名 + 序号/总数
        header_frame = tk.Frame(inner_pad, bg=COLORS["primary"], padx=20, pady=12)
        header_frame.pack(fill="x")

        category = card.get("category", "")
        info_text = f"{category}   |   {self.current_index + 1} / {len(self.current_cards)}"
        tk.Label(header_frame, text=info_text, font=FONT_HEADING,
                 fg=COLORS["white"], bg=COLORS["primary"]).pack(anchor="w")

        # 卡片内容区
        if self.is_back_shown:
            self._render_back(inner_pad, card)
        else:
            self._render_front(inner_pad, card)

        # 导航按钮
        nav_frame = tk.Frame(self.card_container, bg=COLORS["bg_content"])
        nav_frame.pack(fill="x", pady=15)

        prev_btn = self.create_button(nav_frame, "◀ 上一张", command=self._prev_card, style="secondary")
        prev_btn.pack(side="left", padx=10)

        flip_btn_text = "隐藏答案" if self.is_back_shown else "点击查看答案"
        flip_style = "danger" if self.is_back_shown else "primary"
        flip_btn = self.create_button(nav_frame, flip_btn_text, command=self._flip_card, style=flip_style)
        flip_btn.pack(side="left", padx=10)

        shuffle_btn = self.create_button(nav_frame, "🔀 打乱顺序", command=self._shuffle_cards, style="warning")
        shuffle_btn.pack(side="left", padx=10)

        next_btn = self.create_button(nav_frame, "下一张 ▶", command=self._next_card, style="success")
        next_btn.pack(side="left", padx=10)

    def _render_front(self, parent, card):
        """渲染卡片正面（问题）"""
        content_frame = tk.Frame(parent, bg=COLORS["primary_light"], padx=30, pady=30)
        content_frame.pack(fill="both", expand=True)

        tk.Label(content_frame, text="问题", font=FONT_HEADING,
                 fg=COLORS["white"], bg=COLORS["primary_light"]).pack(anchor="w")

        tk.Frame(content_frame, height=2, bg=COLORS["white"]).pack(fill="x", pady=10)

        front_text = card.get("front", "")
        tk.Label(content_frame, text=front_text, font=FONT_TITLE,
                 fg=COLORS["white"], bg=COLORS["primary_light"],
                 wraplength=800, justify="left").pack(anchor="w", pady=20)

    def _render_back(self, parent, card):
        """渲染卡片背面（答案）"""
        content_frame = tk.Frame(parent, bg="#d4edda", padx=30, pady=30)
        content_frame.pack(fill="both", expand=True)

        tk.Label(content_frame, text="答案", font=FONT_HEADING,
                 fg=COLORS["success"], bg="#d4edda").pack(anchor="w")

        tk.Frame(content_frame, height=2, bg=COLORS["success"]).pack(fill="x", pady=10)

        back_text = card.get("back", "")
        back_box = scrolledtext.ScrolledText(content_frame, font=FONT_BODY,
                                             fg=COLORS["text_main"], bg="#ffffff",
                                             wrap="word", bd=1, relief="solid",
                                             height=12, padx=15, pady=15)
        back_box.pack(fill="both", expand=True, pady=10)
        back_box.insert("1.0", back_text)
        back_box.config(state="disabled")

    def _render_empty(self):
        """渲染空状态"""
        empty_frame = tk.Frame(self.card_container, bg=COLORS["bg_content"])
        empty_frame.pack(expand=True, pady=40)

        tk.Label(empty_frame, text="📭", font=("Microsoft YaHei UI", 48),
                 bg=COLORS["bg_content"]).pack(pady=10)

        tk.Label(empty_frame, text="该分类暂无卡片", font=FONT_TITLE,
                 fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(pady=10)

    def _flip_card(self):
        """切换正面/背面"""
        self.is_back_shown = not self.is_back_shown
        self._render_card()

    def _prev_card(self):
        """上一张卡片"""
        if self.current_index > 0:
            self.current_index -= 1
            self.is_back_shown = False
            self._render_card()
        else:
            self.set_status("已是第一张卡片")

    def _next_card(self):
        """下一张卡片"""
        if self.current_index < len(self.current_cards) - 1:
            self.current_index += 1
            self.is_back_shown = False
            self._render_card()
        else:
            self.set_status("已是最后一张卡片")

    def _shuffle_cards(self):
        """打乱顺序"""
        self.current_cards = self.data_manager.shuffle_memory_cards(self.current_cards)
        self.current_index = 0
        self.is_back_shown = False
        self._render_card()
        self.set_status("已打乱顺序，从第一张开始")

    def refresh(self):
        """刷新页面"""
        self._render_card()
