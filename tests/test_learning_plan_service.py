import pytest
from unittest.mock import MagicMock
from app.core.learning_plan_service import LearningPlanService


class TestLearningPlanService:
    """LearningPlanService单元测试"""

    def setup_method(self):
        """设置mock依赖"""
        self.mock_dm = MagicMock()
        self.mock_pm = MagicMock()
        self.mock_analysis = MagicMock()
        self.mock_pm.get_data_dir.return_value = "/tmp/test_data"
        self.mock_pm._load_json.return_value = {
            "daily_plans": [],
            "goals": {}
        }
        self.plan_service = LearningPlanService(self.mock_dm, self.mock_pm, self.mock_analysis)

    def test_set_learning_goal(self):
        """测试设置学习目标"""
        self.mock_pm.get_exam_history.return_value = []
        self.mock_pm.get_overall_progress.return_value = {"total_completed": 0}
        
        self.plan_service.set_learning_goal("daily_questions", 50)
        
        goals = self.plan_service.get_goals()
        assert "daily_questions" in goals
        assert goals["daily_questions"]["target"] == 50

    def test_get_goals(self):
        """测试获取学习目标"""
        self.plan_service.plans = {
            "daily_plans": [],
            "goals": {
                "total_questions": {"target": 50, "deadline": "2026-07-01"}
            }
        }
        self.mock_pm.get_exam_history.return_value = []
        self.mock_pm.get_overall_progress.return_value = {"total_completed": 10}
        
        goals = self.plan_service.get_goals()
        
        assert "total_questions" in goals
        assert goals["total_questions"]["progress_percent"] == 20.0

    def test_generate_daily_plan(self):
        """测试生成每日计划"""
        self.mock_analysis.analyze_wrong_questions.return_value = {
            "weak_points": [
                {"knowledge_point": "知识点A"},
                {"knowledge_point": "知识点B"},
            ],
            "subject_stats": {},
            "overall_summary": {"total_wrong": 0}
        }
        
        plan = self.plan_service.generate_daily_plan("2026-06-17")
        
        assert plan["date"] == "2026-06-17"
        assert len(plan["tasks"]) >= 2
        assert plan["status"] == "pending"

    def test_generate_daily_plan_with_wrong_questions(self):
        """测试生成有错题的每日计划"""
        self.mock_analysis.analyze_wrong_questions.return_value = {
            "weak_points": [],
            "subject_stats": {},
            "overall_summary": {"total_wrong": 15}
        }
        
        plan = self.plan_service.generate_daily_plan("2026-06-17")
        
        has_wrong_task = any(t["type"] == "wrong" for t in plan["tasks"])
        assert has_wrong_task

    def test_generate_daily_plan_existing(self):
        """测试生成已存在的计划"""
        existing_plan = {
            "date": "2026-06-17",
            "tasks": [],
            "status": "completed"
        }
        self.plan_service.plans = {
            "daily_plans": [existing_plan],
            "goals": {}
        }
        
        plan = self.plan_service.generate_daily_plan("2026-06-17")
        
        assert plan["status"] == "completed"

    def test_mark_task_completed(self):
        """测试标记任务完成"""
        self.plan_service.plans = {
            "daily_plans": [{
                "date": "2026-06-17",
                "tasks": [{"id": "task1"}],
                "completed_tasks": []
            }],
            "goals": {}
        }
        
        self.plan_service.mark_task_completed("2026-06-17", "task1")
        
        status = self.plan_service.get_plan_status("2026-06-17")
        assert status["completed_tasks"] == 1

    def test_get_plan_status(self):
        """测试获取计划状态"""
        self.plan_service.plans = {
            "daily_plans": [{
                "date": "2026-06-17",
                "tasks": [{"id": "task1"}, {"id": "task2"}],
                "completed_tasks": ["task1"]
            }],
            "goals": {}
        }
        
        status = self.plan_service.get_plan_status("2026-06-17")
        
        assert status["total_tasks"] == 2
        assert status["completed_tasks"] == 1
        assert status["progress"] == 50.0
        assert status["status"] == "in_progress"

    def test_get_plan_status_not_found(self):
        """测试获取不存在的计划状态"""
        self.plan_service.plans = {
            "daily_plans": [],
            "goals": {}
        }
        
        status = self.plan_service.get_plan_status("2026-06-17")
        
        assert status["total_tasks"] == 0
        assert status["completed_tasks"] == 0
        assert status["progress"] == 0

    def test_get_weekly_plan(self):
        """测试获取周计划"""
        self.plan_service.plans = {
            "daily_plans": [
                {
                    "date": "2026-06-15",
                    "tasks": [{"id": "t1"}, {"id": "t2"}],
                    "completed_tasks": ["t1"]
                }
            ],
            "goals": {}
        }
        
        weekly_plan = self.plan_service.get_weekly_plan("2026-06-15")
        
        assert weekly_plan["week_start"] == "2026-06-15"
        assert len(weekly_plan["days"]) == 7
        assert "summary" in weekly_plan

    def test_get_plan_history(self):
        """测试获取计划历史"""
        self.plan_service.plans = {
            "daily_plans": [],
            "goals": {}
        }
        
        history = self.plan_service.get_plan_history(days=3)
        
        assert len(history) == 3
        for day in history:
            assert "date" in day
            assert "progress" in day

    def test_reset_plan(self):
        """测试重置计划"""
        self.plan_service.plans = {
            "daily_plans": [
                {"date": "2026-06-17", "tasks": []},
                {"date": "2026-06-18", "tasks": []}
            ],
            "goals": {}
        }
        
        self.plan_service.reset_plan("2026-06-17")
        
        assert len(self.plan_service.plans["daily_plans"]) == 1
        assert self.plan_service.plans["daily_plans"][0]["date"] == "2026-06-18"

    def test_get_plan_for_weak_points(self):
        """测试获取薄弱知识点专项计划"""
        self.mock_dm.get_questions.return_value = [
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点B"},
        ]
        
        plan = self.plan_service.get_plan_for_weak_points(["知识点A", "知识点B"])
        
        assert plan["type"] == "focus"
        assert len(plan["tasks"]) == 4
        assert plan["estimated_duration"] == 50