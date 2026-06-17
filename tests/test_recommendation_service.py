import pytest
from unittest.mock import MagicMock
from app.core.recommendation_service import RecommendationService


class TestRecommendationService:
    """RecommendationService单元测试"""

    def setup_method(self):
        """设置mock依赖"""
        self.mock_dm = MagicMock()
        self.mock_pm = MagicMock()
        self.mock_analysis = MagicMock()
        self.recommendation = RecommendationService(self.mock_dm, self.mock_pm, self.mock_analysis)

    def test_recommend_focus_questions(self):
        """测试推荐重点练习题目"""
        self.mock_analysis.get_weakest_knowledge_points.return_value = [
            {"knowledge_point": "知识点A", "subject": "民法"}
        ]
        self.mock_pm.get_wrong_questions.return_value = []
        self.mock_dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "knowledge_point": "知识点A", "question": "题1"},
            {"id": 2, "subject": "民法", "knowledge_point": "知识点A", "question": "题2"},
        ]
        
        questions = self.recommendation.recommend_focus_questions(count=5)
        
        assert len(questions) <= 5
        assert "recommend_reason" in questions[0]

    def test_recommend_focus_questions_no_weak_points(self):
        """测试无薄弱点时的推荐"""
        self.mock_analysis.get_weakest_knowledge_points.return_value = []
        self.mock_pm.get_wrong_questions.return_value = []
        self.mock_dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "题1"},
            {"id": 2, "subject": "刑法", "question": "题2"},
        ]
        
        questions = self.recommendation.recommend_focus_questions(count=5)
        
        assert len(questions) <= 5
        assert questions[0]["recommend_reason"] == "随机推荐"

    def test_recommend_knowledge_point_review(self):
        """测试推荐知识点复习"""
        self.mock_analysis.get_weakest_knowledge_points.return_value = [
            {"knowledge_point": "知识点A", "subject": "民法", "wrong_count": 3},
            {"knowledge_point": "知识点B", "subject": "刑法", "wrong_count": 2},
        ]
        self.mock_dm.get_knowledge_points.return_value = [
            {"title": "知识点A", "subject": "民法", "content": "内容"},
            {"title": "知识点B", "subject": "刑法", "content": "内容"},
        ]
        self.mock_dm.get_questions.return_value = [
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点B"},
        ]
        
        recommendations = self.recommendation.recommend_knowledge_point_review(limit=2)
        
        assert len(recommendations) == 2
        assert recommendations[0]["priority"] == 4
        assert recommendations[1]["priority"] == 3

    def test_recommend_knowledge_point_review_filter_by_subject(self):
        """测试按科目筛选知识点复习推荐"""
        self.mock_analysis.get_weakest_knowledge_points.return_value = [
            {"knowledge_point": "知识点A", "subject": "民法", "wrong_count": 3},
            {"knowledge_point": "知识点B", "subject": "刑法", "wrong_count": 2},
        ]
        self.mock_dm.get_knowledge_points.return_value = []
        self.mock_dm.get_questions.return_value = []
        
        recommendations = self.recommendation.recommend_knowledge_point_review(subject="民法", limit=2)
        
        assert len(recommendations) == 1
        assert recommendations[0]["subject"] == "民法"

    def test_calculate_priority(self):
        """测试优先级计算"""
        assert self.recommendation._calculate_priority(0) == 1
        assert self.recommendation._calculate_priority(1) == 2
        assert self.recommendation._calculate_priority(2) == 3
        assert self.recommendation._calculate_priority(3) == 4
        assert self.recommendation._calculate_priority(5) == 5
        assert self.recommendation._calculate_priority(10) == 5

    def test_count_related_questions(self):
        """测试统计相关题目数量"""
        self.mock_dm.get_questions.return_value = [
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点A"},
            {"knowledge_point": "知识点B"},
        ]
        
        count = self.recommendation._count_related_questions("知识点A", "民法")
        
        assert count == 2

    def test_generate_daily_recommendation(self):
        """测试生成每日推荐"""
        self.mock_analysis.get_weakest_subjects.return_value = [
            {"subject": "民法", "error_rate": 50.0}
        ]
        self.mock_analysis.get_weakest_knowledge_points.return_value = [
            {"knowledge_point": "知识点A", "subject": "民法", "wrong_count": 3}
        ]
        self.mock_dm.get_questions.return_value = []
        self.mock_pm.get_wrong_questions.return_value = []
        
        daily = self.recommendation.generate_daily_recommendation()
        
        assert "focus_subjects" in daily
        assert "weak_knowledge_points" in daily
        assert "practice_questions" in daily
        assert "review_knowledge_points" in daily
        assert "learning_tips" in daily
        assert len(daily["learning_tips"]) > 0

    def test_generate_daily_recommendation_no_weak(self):
        """测试无薄弱点时的每日推荐"""
        self.mock_analysis.get_weakest_subjects.return_value = []
        self.mock_analysis.get_weakest_knowledge_points.return_value = []
        self.mock_dm.get_questions.return_value = []
        self.mock_pm.get_wrong_questions.return_value = []
        
        daily = self.recommendation.generate_daily_recommendation()
        
        assert "暂无明显薄弱知识点" in daily["learning_tips"][0]

    def test_generate_learning_tips(self):
        """测试生成学习建议"""
        weak_kps = [
            {"knowledge_point": "知识点A", "subject": "民法"},
            {"knowledge_point": "知识点B", "subject": "刑法"},
        ]
        
        tips = self.recommendation._generate_learning_tips(weak_kps)
        
        assert len(tips) > 0
        assert "知识点A" in tips[1]
        assert "知识点B" in tips[2]

    def test_generate_learning_tips_empty(self):
        """测试无薄弱点时的学习建议"""
        tips = self.recommendation._generate_learning_tips([])
        
        assert "暂无明显薄弱知识点" in tips[0]

    def test_recommend_by_knowledge_point(self):
        """测试按知识点推荐题目"""
        self.mock_dm.get_questions.return_value = [
            {"id": 1, "knowledge_point": "知识点A", "question": "题1"},
            {"id": 2, "knowledge_point": "知识点A", "question": "题2"},
            {"id": 3, "knowledge_point": "知识点B", "question": "题3"},
        ]
        
        questions = self.recommendation.recommend_by_knowledge_point("知识点A", count=2)
        
        assert len(questions) == 2
        assert all(q["knowledge_point"] == "知识点A" for q in questions)

    def test_get_personalized_plan(self):
        """测试获取个性化学习计划"""
        self.mock_analysis.analyze_wrong_questions.return_value = {
            "overall_summary": {"total_wrong": 5, "subject_count": 2},
            "weak_points": [{"knowledge_point": "知识点A"}],
            "subject_stats": {"民法": {"count": 3}}
        }
        
        plan = self.recommendation.get_personalized_plan()
        
        assert "current_status" in plan
        assert "weak_points" in plan
        assert "recommendations" in plan
        assert len(plan["recommendations"]) >= 2

    def test_get_personalized_plan_no_wrong(self):
        """测试无错题时的个性化计划"""
        self.mock_analysis.analyze_wrong_questions.return_value = {
            "overall_summary": {"total_wrong": 0, "subject_count": 0},
            "weak_points": [],
            "subject_stats": {}
        }
        
        plan = self.recommendation.get_personalized_plan()
        
        assert len(plan["recommendations"]) == 1
        assert plan["recommendations"][0]["type"] == "maintain"