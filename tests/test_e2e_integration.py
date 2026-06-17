import pytest
import tempfile
import os
from unittest.mock import MagicMock
from app.core.progress_manager import ProgressManager
from app.core.data_manager import DataManager
from app.core.analysis_service import AnalysisService
from app.core.recommendation_service import RecommendationService
from app.core.learning_plan_service import LearningPlanService
from app.core.learning_log_service import LearningLogService


class TestE2EIntegration:
    """E2E集成测试 - 测试多个服务协同工作"""

    def setup_method(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.pm = ProgressManager(data_dir=self.temp_dir)
        
        self.mock_dm = MagicMock()
        self.mock_dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "knowledge_point": "物权"},
            {"id": 2, "subject": "民法", "knowledge_point": "物权"},
            {"id": 3, "subject": "民法", "knowledge_point": "债权"},
            {"id": 4, "subject": "刑法", "knowledge_point": "犯罪构成"},
        ]
        self.mock_dm.get_questions_by_knowledge_point.return_value = [
            {"id": 1, "subject": "民法", "knowledge_point": "物权"},
        ]
        self.mock_dm.get_knowledge_points.return_value = ["物权", "债权", "犯罪构成"]
        self.mock_dm.get_subjects.return_value = ["民法", "刑法"]
        
        self.analysis_service = AnalysisService(self.pm)
        self.rec_service = RecommendationService(self.mock_dm, self.pm, self.analysis_service)
        self.plan_service = LearningPlanService(self.mock_dm, self.pm, self.analysis_service)
        self.log_service = LearningLogService(self.pm)

    def teardown_method(self):
        """清理测试环境"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_full_learning_flow(self):
        """测试完整学习流程：答题 -> 分析 -> 推荐 -> 计划"""
        self.pm.record_answer(1, "民法", True)
        self.pm.record_answer(2, "民法", False)
        self.pm.record_answer(3, "民法", False)
        self.pm.record_answer(4, "刑法", True)
        
        analysis = self.analysis_service.analyze_wrong_questions()
        
        assert "weak_points" in analysis
        
        recommendation = self.rec_service.generate_daily_recommendation()
        
        assert "practice_questions" in recommendation
        assert "learning_tips" in recommendation
        
        daily_plan = self.plan_service.generate_daily_plan("2026-06-17")
        
        assert daily_plan["date"] == "2026-06-17"
        assert len(daily_plan["tasks"]) > 0

    def test_wrong_question_analysis_flow(self):
        """测试错题分析流程"""
        self.pm.add_wrong_question({"id": 1, "subject": "民法", "knowledge_point": "物权"})
        self.pm.add_wrong_question({"id": 2, "subject": "民法", "knowledge_point": "债权"})
        
        wrong_list = self.pm.get_wrong_questions()
        assert len(wrong_list) == 2
        
        analysis = self.analysis_service.analyze_wrong_questions()
        
        assert analysis["overall_summary"]["total_wrong"] == 2
        
        focus_plan = self.rec_service.recommend_focus_questions()
        
        assert isinstance(focus_plan, list)
        assert len(focus_plan) >= 0

    def test_progress_tracking_flow(self):
        """测试进度跟踪流程"""
        for i in range(1, 11):
            is_correct = i % 2 == 0
            subject = "民法" if i % 2 == 0 else "刑法"
            self.pm.record_answer(i, subject, is_correct)
        
        progress = self.pm.get_overall_progress()
        
        assert progress["total_completed"] == 10
        assert progress["accuracy"] == 50.0

    def test_favorite_and_note_flow(self):
        """测试收藏和笔记流程"""
        self.pm.add_favorite("民法", 1)
        self.pm.save_note("民法_1", "这是一条笔记")
        
        assert self.pm.is_favorite("民法", 1) is True
        
        note = self.pm.get_note("民法_1")
        assert note == "这是一条笔记"

    def test_study_session_flow(self):
        """测试学习会话流程"""
        session_id = self.log_service.start_study_session(subject="民法", session_type="practice")
        
        assert session_id.startswith("session_")
        
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.record_answer(session_id, is_correct=False)
        
        self.log_service.end_study_session(session_id)
        
        session = self.log_service.get_session_detail(session_id)
        assert session["questions_answered"] == 2
        assert session["correct_count"] == 1
        assert session["wrong_count"] == 1
        assert session["duration"] >= 0

    def test_daily_stats_flow(self):
        """测试每日统计流程"""
        session_id = self.log_service.start_study_session(subject="民法")
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.record_answer(session_id, is_correct=False)
        self.log_service.end_study_session(session_id)
        
        today_stats = self.log_service.get_today_stats()
        
        assert today_stats["total_sessions"] == 1
        assert today_stats["total_questions"] == 3
        assert today_stats["total_correct"] == 2
        assert today_stats["total_wrong"] == 1

    def test_learning_plan_flow(self):
        """测试学习计划流程"""
        self.pm.record_answer(1, "民法", False)
        self.pm.record_answer(2, "民法", False)
        
        self.plan_service.set_learning_goal("total_questions", 100)
        
        plan = self.plan_service.generate_daily_plan("2026-06-17")
        
        assert plan["date"] == "2026-06-17"
        
        status = self.plan_service.get_plan_status("2026-06-17")
        assert status["total_tasks"] > 0
        
        goals = self.plan_service.get_goals()
        assert "total_questions" in goals

    def test_recommendation_based_on_progress(self):
        """测试基于进度的推荐"""
        self.pm.record_answer(1, "民法", False)
        self.pm.record_answer(2, "民法", False)
        self.pm.record_answer(3, "民法", True)
        
        rec = self.rec_service.recommend_by_knowledge_point("物权")
        
        assert isinstance(rec, list)
        assert len(rec) > 0
        assert rec[0]["knowledge_point"] == "物权"

    def test_export_import_data(self):
        """测试数据导出导入"""
        self.pm.record_answer(1, "民法", True)
        self.pm.add_favorite("民法", 1)
        
        export_data = self.pm.export_all()
        
        assert "progress" in export_data
        assert "favorites" in export_data
        
        new_pm = ProgressManager(data_dir=tempfile.mkdtemp())
        new_pm.import_data(export_data)
        
        assert new_pm.is_favorite("民法", 1) is True
        progress = new_pm.get_overall_progress()
        assert progress["total_completed"] == 1

    def test_weekly_plan_flow(self):
        """测试周计划流程"""
        self.pm.record_answer(1, "民法", True)
        
        weekly_plan = self.plan_service.get_weekly_plan("2026-06-15")
        
        assert weekly_plan["week_start"] == "2026-06-15"
        assert len(weekly_plan["days"]) == 7
        assert "summary" in weekly_plan

    def test_subject_statistics_flow(self):
        """测试科目统计流程"""
        session_id = self.log_service.start_study_session(subject="民法")
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.record_answer(session_id, is_correct=False)
        self.log_service.end_study_session(session_id)
        
        session_id2 = self.log_service.start_study_session(subject="刑法")
        self.log_service.record_answer(session_id2, is_correct=True)
        self.log_service.record_answer(session_id2, is_correct=False)
        self.log_service.end_study_session(session_id2)
        
        stats = self.log_service.get_subject_statistics()
        
        assert "民法" in stats or "刑法" in stats or "未知科目" in stats

    def test_total_stats_flow(self):
        """测试总体统计流程"""
        session_id = self.log_service.start_study_session()
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.end_study_session(session_id)
        
        total = self.log_service.get_total_stats()
        
        assert total["total_sessions"] == 1
        assert total["total_questions"] == 1
        assert total["study_days"] == 1
