# -*- coding: utf-8 -*-
"""
2026法考辅助学习助手 - 主入口
=================================

模块化三层架构:
    app/data/        数据层（题库、知识点、背诵卡片）
    app/core/        业务逻辑层（DataManager、ProgressManager、AppState）
    app/ui/          界面层（主框架 + 各功能页面）

运行方式:
    python main.py
"""

import tkinter as tk
import sys
import os

# 确保可以导入 app 包
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# -------- 核心层 --------
from app.core import DataManager, ProgressManager, AppState
from app.core.analysis_service import AnalysisService
from app.core.recommendation_service import RecommendationService
from app.core.learning_plan_service import LearningPlanService
from app.core.learning_log_service import LearningLogService

# -------- UI 层 --------
from app.ui.main_frame import MainFrame
from app.ui.practice_page import PracticePage
from app.ui.notes_page import NotesPage
from app.ui.progress_page import ProgressPage
from app.ui.memory_page import MemoryPage
from app.ui.exam_page import ExamPage
from app.ui.wrong_page import WrongQuestionsPage
from app.ui.analysis_page import AnalysisPage
from app.ui.recommendation_page import RecommendationPage
from app.ui.learning_plan_page import LearningPlanPage
from app.ui.learning_report_page import LearningReportPage


def main():
    # -------- 初始化核心对象 --------
    data_manager = DataManager()
    progress_manager = ProgressManager()
    app_state = AppState()

    # -------- 初始化智能学习服务 --------
    analysis_service = AnalysisService(progress_manager)
    recommendation_service = RecommendationService(data_manager, progress_manager, analysis_service)
    learning_plan_service = LearningPlanService(data_manager, progress_manager, analysis_service)
    learning_log_service = LearningLogService(progress_manager)

    # -------- 创建根窗口 --------
    root = tk.Tk()
    root.title("2026法考辅助学习助手")
    root.geometry("1200x800")
    root.minsize(1000, 700)

    # -------- 创建主框架（负责顶部标题栏、左侧导航、底部状态栏） --------
    main_frame = MainFrame(root, data_manager, progress_manager, app_state,
                           analysis_service, recommendation_service,
                           learning_plan_service, learning_log_service)

    # -------- 获取内容区容器 --------
    content_frame = main_frame.get_content_frame()
    status_updater = main_frame.set_status

    # -------- 注册并构建所有功能页面 --------
    pages = {}

    # 1. 题库练习
    pages["practice"] = PracticePage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["practice"].build()

    # 2. 知识点笔记
    pages["notes"] = NotesPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["notes"].build()

    # 3. 进度管理
    pages["progress"] = ProgressPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["progress"].build()

    # 4. 背诵模式
    pages["memory"] = MemoryPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["memory"].build()

    # 5. 模拟考试
    pages["exam"] = ExamPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["exam"].build()

    # 6. 错题本练习
    pages["wrong"] = WrongQuestionsPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
    )
    pages["wrong"].build()

    # 7. 错题分析
    pages["analysis"] = AnalysisPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
        analysis_service=analysis_service,
    )
    pages["analysis"].build()

    # 8. 智能推荐
    pages["recommendation"] = RecommendationPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
        recommendation_service=recommendation_service,
    )
    pages["recommendation"].build()

    # 9. 学习计划
    pages["plan"] = LearningPlanPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
        learning_plan_service=learning_plan_service,
    )
    pages["plan"].build()

    # 10. 学习报告
    pages["report"] = LearningReportPage(
        parent=content_frame,
        data_manager=data_manager,
        progress_manager=progress_manager,
        app_state=app_state,
        on_status_update=status_updater,
        learning_log_service=learning_log_service,
    )
    pages["report"].build()

    # -------- 将页面注册到主框架（用于导航切换） --------
    for key, page in pages.items():
        main_frame.register_page(key, page)

    # -------- 默认显示题库练习页面 --------
    main_frame.show_page("practice")

    # -------- 状态栏欢迎信息 --------
    stats = data_manager.get_stats()
    main_frame.set_status(
        f"欢迎使用 2026法考辅助学习助手 | "
        f"题库 {stats['total_questions']} 题 · "
        f"知识点 {stats['total_knowledge_points']} 个 · "
        f"背诵卡片 {stats['total_memory_cards']} 张"
    )

    # -------- 主事件循环 --------
    root.mainloop()


if __name__ == "__main__":
    main()
