import pytest
from unittest.mock import MagicMock
from app.core.analysis_service import AnalysisService


class TestAnalysisService:
    """AnalysisService单元测试"""

    def setup_method(self):
        """设置mock的ProgressManager"""
        self.mock_pm = MagicMock()
        self.analysis = AnalysisService(self.mock_pm)

    def test_analyze_wrong_questions_empty(self):
        """测试分析空错题数据"""
        self.mock_pm.get_wrong_questions.return_value = []
        
        result = self.analysis.analyze_wrong_questions()
        
        assert "subject_stats" in result
        assert "chapter_stats" in result
        assert "knowledge_point_stats" in result
        assert "weak_points" in result
        assert "overall_summary" in result
        assert result["overall_summary"]["total_wrong"] == 0

    def test_analyze_wrong_questions_with_data(self):
        """测试分析有错题数据"""
        wrong_questions = [
            {"subject": "民法", "chapter": "民法总则", "knowledge_point": "知识点A"},
            {"subject": "民法", "chapter": "民法总则", "knowledge_point": "知识点A"},
            {"subject": "民法", "chapter": "物权法", "knowledge_point": "知识点B"},
            {"subject": "刑法", "chapter": "刑法总则", "knowledge_point": "知识点C"},
        ]
        self.mock_pm.get_wrong_questions.return_value = wrong_questions
        
        result = self.analysis.analyze_wrong_questions()
        
        assert result["overall_summary"]["total_wrong"] == 4
        assert "民法" in result["subject_stats"]
        assert "刑法" in result["subject_stats"]
        assert len(result["weak_points"]) >= 1

    def test_get_subject_stats(self):
        """测试科目统计"""
        wrong_questions = [
            {"subject": "民法", "chapter": "民法总则"},
            {"subject": "民法", "chapter": "物权法"},
            {"subject": "刑法", "chapter": "刑法总则"},
        ]
        
        stats = self.analysis._get_subject_stats(wrong_questions)
        
        assert stats["民法"]["count"] == 2
        assert stats["刑法"]["count"] == 1
        assert stats["民法"]["percentage"] == 66.7

    def test_get_chapter_stats(self):
        """测试章节统计"""
        wrong_questions = [
            {"subject": "民法", "chapter": "民法总则"},
            {"subject": "民法", "chapter": "民法总则"},
            {"subject": "民法", "chapter": "物权法"},
        ]
        
        stats = self.analysis._get_chapter_stats(wrong_questions)
        
        assert len(stats) == 2
        assert any(v["chapter"] == "民法总则" and v["count"] == 2 for v in stats.values())

    def test_get_knowledge_point_stats(self):
        """测试知识点统计"""
        wrong_questions = [
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
        ]
        
        stats = self.analysis._get_knowledge_point_stats(wrong_questions)
        
        assert stats["知识点A"]["count"] == 2
        assert stats["知识点B"]["count"] == 1

    def test_identify_weak_points(self):
        """测试薄弱点识别"""
        wrong_questions = [
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
            {"subject": "刑法", "knowledge_point": "知识点C"},
        ]
        
        weak_points = self.analysis._identify_weak_points(wrong_questions, threshold=2)
        
        assert len(weak_points) == 2
        assert weak_points[0]["knowledge_point"] == "知识点A"
        assert weak_points[0]["wrong_count"] == 3

    def test_identify_weak_points_no_weak(self):
        """测试无薄弱点情况"""
        wrong_questions = [
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
        ]
        
        weak_points = self.analysis._identify_weak_points(wrong_questions, threshold=2)
        
        assert len(weak_points) == 0

    def test_get_overall_summary(self):
        """测试总体统计摘要"""
        wrong_questions = [
            {"subject": "民法", "chapter": "民法总则", "knowledge_point": "知识点A"},
            {"subject": "刑法", "chapter": "刑法总则", "knowledge_point": "知识点B"},
        ]
        
        summary = self.analysis._get_overall_summary(wrong_questions)
        
        assert summary["total_wrong"] == 2
        assert summary["subject_count"] == 2
        assert summary["chapter_count"] == 2
        assert summary["knowledge_point_count"] == 2

    def test_get_error_rate(self):
        """测试错误率计算"""
        self.mock_pm.get_all_progress.return_value = {
            "民法": {"completed": 10, "correct": 7},
            "刑法": {"completed": 20, "correct": 15},
        }
        self.mock_pm.get_subject_progress.side_effect = lambda subj: {
            "民法": {"completed": 10, "correct": 7},
            "刑法": {"completed": 20, "correct": 15},
        }.get(subj, {"completed": 0, "correct": 0})
        
        error_rates = self.analysis.get_error_rate()
        
        assert error_rates["民法"] == 30.0
        assert error_rates["刑法"] == 25.0

    def test_get_error_rate_zero_completed(self):
        """测试无答题记录时的错误率"""
        self.mock_pm.get_all_progress.return_value = {"民法": {"completed": 0, "correct": 0}}
        self.mock_pm.get_subject_progress.return_value = {"completed": 0, "correct": 0}
        
        error_rates = self.analysis.get_error_rate()
        
        assert error_rates["民法"] == 0.0

    def test_get_error_rate_by_subject(self):
        """测试按科目获取错误率"""
        self.mock_pm.get_subject_progress.return_value = {"completed": 10, "correct": 6}
        
        error_rates = self.analysis.get_error_rate("民法")
        
        assert error_rates["民法"] == 40.0

    def test_get_subject_wrong_detail(self):
        """测试科目详细分析"""
        wrong_questions = [
            {"subject": "民法", "chapter": "民法总则", "knowledge_point": "知识点A"},
            {"subject": "民法", "chapter": "物权法", "knowledge_point": "知识点B"},
        ]
        self.mock_pm.get_wrong_questions.return_value = wrong_questions
        self.mock_pm.get_subject_progress.return_value = {"completed": 20, "correct": 15}
        
        detail = self.analysis.get_subject_wrong_detail("民法")
        
        assert detail["subject"] == "民法"
        assert detail["total_wrong"] == 2
        assert detail["total_completed"] == 20
        assert "chapter_stats" in detail
        assert "knowledge_point_stats" in detail

    def test_get_knowledge_point_wrong(self):
        """测试获取知识点错题"""
        wrong_questions = [
            {"subject": "民法", "knowledge_point": "知识点A", "question": "题1"},
            {"subject": "民法", "knowledge_point": "知识点A", "question": "题2"},
            {"subject": "刑法", "knowledge_point": "知识点B", "question": "题3"},
        ]
        self.mock_pm.get_wrong_questions.return_value = wrong_questions
        
        result = self.analysis.get_knowledge_point_wrong("知识点A")
        
        assert len(result) == 2
        assert all(q["knowledge_point"] == "知识点A" for q in result)

    def test_get_weakest_subjects(self):
        """测试获取最弱科目"""
        self.mock_pm.get_all_progress.return_value = {
            "民法": {"completed": 10, "correct": 5},
            "刑法": {"completed": 20, "correct": 15},
            "行政法": {"completed": 5, "correct": 1},
        }
        self.mock_pm.get_subject_progress.side_effect = lambda subj: {
            "民法": {"completed": 10, "correct": 5},
            "刑法": {"completed": 20, "correct": 15},
            "行政法": {"completed": 5, "correct": 1},
        }.get(subj, {"completed": 0, "correct": 0})
        
        weakest = self.analysis.get_weakest_subjects(limit=2)
        
        assert len(weakest) == 2
        assert weakest[0]["subject"] == "行政法"
        assert weakest[0]["error_rate"] == 80.0

    def test_get_weakest_knowledge_points(self):
        """测试获取最弱知识点"""
        wrong_questions = [
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "民法", "knowledge_point": "知识点A"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
            {"subject": "刑法", "knowledge_point": "知识点B"},
            {"subject": "行政法", "knowledge_point": "知识点C"},
        ]
        self.mock_pm.get_wrong_questions.return_value = wrong_questions
        
        weakest = self.analysis.get_weakest_knowledge_points(limit=3)
        
        assert len(weakest) == 3
        assert weakest[0]["wrong_count"] == 3
        assert weakest[1]["wrong_count"] == 2
        assert weakest[2]["wrong_count"] == 1

    def test_analyze_wrong_questions_filter_by_subject(self):
        """测试按科目筛选分析"""
        all_wrong = [
            {"subject": "民法", "chapter": "民法总则", "knowledge_point": "知识点A"},
            {"subject": "民法", "chapter": "物权法", "knowledge_point": "知识点B"},
            {"subject": "刑法", "chapter": "刑法总则", "knowledge_point": "知识点C"},
        ]
        self.mock_pm.get_wrong_questions.return_value = [all_wrong[0], all_wrong[1]]
        
        result = self.analysis.analyze_wrong_questions("民法")
        
        assert result["overall_summary"]["total_wrong"] == 2
        assert "刑法" not in result["subject_stats"]