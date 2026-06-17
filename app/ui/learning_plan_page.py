import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from .base_page import BasePage
from .theme import COLORS, FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL


class LearningPlanPage(BasePage):
    """学习计划页面 - 展示和管理学习计划"""

    def __init__(self, parent, data_manager=None, progress_manager=None, app_state=None, 
                 on_status_update=None, learning_plan_service=None):
        super().__init__(parent, data_manager, progress_manager, app_state, on_status_update)
        self.learning_plan_service = learning_plan_service
        self.current_view = "daily"

    def build(self):
        """构建页面内容"""
        main_container = tk.Frame(self.frame, bg=COLORS["bg_content"])
        main_container.pack(fill="both", expand=True)

        self.create_title(main_container, "学习计划", "管理您的每日和每周学习计划")

        top_row = tk.Frame(main_container, bg=COLORS["bg_content"])
        top_row.pack(fill="x", pady=(0, 15))

        view_buttons = tk.Frame(top_row, bg=COLORS["bg_content"])
        view_buttons.pack(side="left")

        self.view_var = tk.StringVar(value="daily")
        
        btn_daily = tk.Radiobutton(view_buttons, text="每日计划", variable=self.view_var,
                                   value="daily", command=self._on_view_change,
                                   font=FONT_BODY, bg=COLORS["bg_content"], fg=COLORS["text_main"],
                                   selectcolor=COLORS["bg_content"], activebackground=COLORS["light_gray"])
        btn_daily.pack(side="left", padx=10)

        btn_weekly = tk.Radiobutton(view_buttons, text="每周计划", variable=self.view_var,
                                    value="weekly", command=self._on_view_change,
                                    font=FONT_BODY, bg=COLORS["bg_content"], fg=COLORS["text_main"],
                                    selectcolor=COLORS["bg_content"], activebackground=COLORS["light_gray"])
        btn_weekly.pack(side="left", padx=10)

        generate_btn = self.create_button(top_row, "生成今日计划", 
                                         command=self._on_generate_plan, style="primary")
        generate_btn.pack(side="right")

        self.create_separator(main_container)

        content_frame = tk.Frame(main_container, bg=COLORS["bg_content"])
        content_frame.pack(fill="both", expand=True)

        if self.current_view == "daily":
            self._build_daily_plan(content_frame)
        else:
            self._build_weekly_plan(content_frame)

    def _build_daily_plan(self, parent):
        """构建每日计划"""
        today = datetime.now().strftime("%Y-%m-%d")
        plan = self.learning_plan_service._get_existing_plan(today)

        if not plan:
            empty_frame = tk.Frame(parent, bg=COLORS["bg_content"])
            empty_frame.pack(fill="both", expand=True)
            tk.Label(empty_frame, text="今日暂无学习计划", font=FONT_HEADING,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack(pady=20)
            tk.Label(empty_frame, text="点击上方按钮生成今日计划", font=FONT_BODY,
                     fg=COLORS["text_secondary"], bg=COLORS["bg_content"]).pack()
            return

        status = self.learning_plan_service.get_plan_status(today)
        
        status_frame = tk.Frame(parent, bg=COLORS["bg_highlight"])
        status_frame.pack(fill="x", pady=(0, 15), padx=5)
        
        tk.Label(status_frame, text=f"📅 {today} | 完成进度: {status['progress']}%", font=FONT_HEADING,
                 fg=COLORS["dark"], bg=COLORS["bg_highlight"]).pack(anchor="w", padx=10, pady=10)

        tasks_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        tasks_frame.pack(fill="both", expand=True)

        for task in plan["tasks"]:
            is_completed = task["id"] in plan.get("completed_tasks", [])
            self._build_task_card(tasks_frame, task, is_completed)

    def _build_task_card(self, parent, task, is_completed):
        """构建任务卡片"""
        card_bg = COLORS["light"] if is_completed else COLORS["white"]
        card = tk.Frame(parent, bg=card_bg, relief="solid", 
                       borderwidth=1, highlightbackground=COLORS["border_light"],
                       highlightthickness=1)
        card.pack(fill="x", pady=(0, 10), padx=5)

        top_row = tk.Frame(card, bg=card_bg)
        top_row.pack(fill="x", pady=10, padx=10)

        checkbox_var = tk.BooleanVar(value=is_completed)
        checkbox = tk.Checkbutton(top_row, variable=checkbox_var, 
                                  command=lambda: self._on_toggle_task(task["id"], checkbox_var.get()),
                                  bg=card_bg, activebackground=card_bg)
        checkbox.pack(side="left", padx=(0, 10))

        tk.Label(top_row, text=task["title"], font=FONT_HEADING,
                 fg=COLORS["text_main"] if not is_completed else COLORS["text_muted"], 
                 bg=card_bg).pack(side="left")

        priority_badge = self._get_priority_badge(task.get("priority", "low"), card_bg)
        priority_badge.pack(side="right")

        tk.Label(card, text=task["description"], font=FONT_BODY,
                 fg=COLORS["text_secondary"], bg=card_bg).pack(anchor="w", padx=(35, 10))

        info_frame = tk.Frame(card, bg=card_bg)
        info_frame.pack(fill="x", padx=35, pady=(5, 10))

        if task.get("duration"):
            tk.Label(info_frame, text=f"⏱️ {task['duration']}分钟", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=card_bg).pack(side="left")

        if task.get("question_count"):
            tk.Label(info_frame, text=f"📝 {task['question_count']}题", font=FONT_SMALL,
                     fg=COLORS["text_secondary"], bg=card_bg).pack(side="right")

    def _get_priority_badge(self, priority, bg):
        """获取优先级标签"""
        colors = {
            "high": COLORS["danger"],
            "medium": COLORS["warning"],
            "low": COLORS["gray"]
        }
        text = {
            "high": "高优先级",
            "medium": "中优先级",
            "low": "低优先级"
        }
        return tk.Label(text=text.get(priority, "优先级"), font=FONT_SMALL,
                        fg=COLORS["white"], bg=colors.get(priority, COLORS["gray"]), padx=5)

    def _build_weekly_plan(self, parent):
        """构建每周计划"""
        weekly_plan = self.learning_plan_service.get_weekly_plan()

        summary_frame = tk.Frame(parent, bg=COLORS["bg_highlight"])
        summary_frame.pack(fill="x", pady=(0, 15), padx=5)
        
        tk.Label(summary_frame, text=f"📅 {weekly_plan['week_start']} 本周学习总结", font=FONT_HEADING,
                 fg=COLORS["dark"], bg=COLORS["bg_highlight"]).pack(anchor="w", padx=10, pady=(10, 5))
        
        summary = weekly_plan["summary"]
        tk.Label(summary_frame, text=f"总任务: {summary['total_tasks']} | "
                                   f"已完成: {summary['completed_tasks']} | "
                                   f"平均进度: {summary['avg_progress']}%", 
                 font=FONT_BODY, fg=COLORS["text_main"], bg=COLORS["bg_highlight"]).pack(anchor="w", padx=10, pady=(0, 10))

        days_frame = tk.Frame(parent, bg=COLORS["bg_content"])
        days_frame.pack(fill="both", expand=True)

        for day in weekly_plan["days"]:
            day_card = tk.Frame(days_frame, bg=COLORS["white"], relief="solid", 
                               borderwidth=1, highlightbackground=COLORS["border_light"],
                               highlightthickness=1)
            day_card.pack(fill="x", pady=(0, 10), padx=5)

            top_row = tk.Frame(day_card, bg=COLORS["white"])
            top_row.pack(fill="x", pady=10, padx=10)

            tk.Label(top_row, text=f"{day['date']} ({day['weekday']})", font=FONT_HEADING,
                     fg=COLORS["text_main"], bg=COLORS["white"]).pack(side="left")

            if day["has_plan"]:
                progress = day["status"]["progress"]
                progress_color = COLORS["success"] if progress == 100 else COLORS["danger"] if progress == 0 else COLORS["warning"]
                tk.Label(top_row, text=f"进度: {progress}%", font=FONT_SMALL,
                         fg=progress_color, bg=COLORS["white"]).pack(side="right")
            else:
                tk.Label(top_row, text="无计划", font=FONT_SMALL,
                         fg=COLORS["text_muted"], bg=COLORS["white"]).pack(side="right")

            if day["status"]["total_tasks"] > 0:
                tk.Label(day_card, text=f"任务数: {day['status']['total_tasks']} | "
                                      f"已完成: {day['status']['completed_tasks']}", 
                         font=FONT_SMALL, fg=COLORS["text_secondary"], 
                         bg=COLORS["white"]).pack(anchor="w", padx=10, pady=(0, 10))

    def _on_view_change(self):
        """视图切换"""
        self.current_view = self.view_var.get()
        self.refresh()

    def _on_generate_plan(self):
        """生成计划"""
        plan = self.learning_plan_service.generate_daily_plan()
        self.set_status(f"已生成今日计划，共 {len(plan['tasks'])} 个任务")
        self.refresh()

    def _on_toggle_task(self, task_id, is_completed):
        """切换任务完成状态"""
        today = datetime.now().strftime("%Y-%m-%d")
        if is_completed:
            self.learning_plan_service.mark_task_completed(today, task_id)
            self.set_status(f"任务已完成")
        self.refresh()