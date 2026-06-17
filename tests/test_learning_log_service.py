import pytest
from unittest.mock import MagicMock
from app.core.learning_log_service import LearningLogService


class TestLearningLogService:
    """LearningLogService单元测试"""

    def setup_method(self):
        """设置mock依赖"""
        self.mock_pm = MagicMock()
        self.mock_pm.get_data_dir.return_value = "/tmp/test_data"
        self.mock_pm._load_json.return_value = {
            "study_sessions": [],
            "daily_stats": {}
        }
        self.log_service = LearningLogService(self.mock_pm)

    def test_start_study_session(self):
        """测试开始学习会话"""
        session_id = self.log_service.start_study_session(subject="民法", session_type="practice")
        
        assert session_id.startswith("session_")
        assert len(self.log_service.logs["study_sessions"]) == 1
        assert self.log_service.logs["study_sessions"][0]["subject"] == "民法"
        assert self.log_service.logs["study_sessions"][0]["session_type"] == "practice"

    def test_start_study_session_no_subject(self):
        """测试开始无科目学习会话"""
        session_id = self.log_service.start_study_session(session_type="review")
        
        assert session_id.startswith("session_")
        assert self.log_service.logs["study_sessions"][0]["subject"] is None
        assert self.log_service.logs["study_sessions"][0]["session_type"] == "review"

    def test_end_study_session(self):
        """测试结束学习会话"""
        session_id = self.log_service.start_study_session()
        
        result = self.log_service.end_study_session(session_id)
        
        assert result is True
        assert self.log_service.logs["study_sessions"][0]["end_time"] is not None
        assert self.log_service.logs["study_sessions"][0]["duration"] >= 0

    def test_end_study_session_not_found(self):
        """测试结束不存在的会话"""
        result = self.log_service.end_study_session("session_unknown")
        
        assert result is False

    def test_record_answer_correct(self):
        """测试记录正确答案"""
        session_id = self.log_service.start_study_session()
        
        self.log_service.record_answer(session_id, is_correct=True)
        self.log_service.record_answer(session_id, is_correct=True)
        
        session = self.log_service.logs["study_sessions"][0]
        assert session["questions_answered"] == 2
        assert session["correct_count"] == 2
        assert session["wrong_count"] == 0

    def test_record_answer_wrong(self):
        """测试记录错误答案"""
        session_id = self.log_service.start_study_session()
        
        self.log_service.record_answer(session_id, is_correct=False)
        
        session = self.log_service.logs["study_sessions"][0]
        assert session["questions_answered"] == 1
        assert session["correct_count"] == 0
        assert session["wrong_count"] == 1

    def test_record_answer_not_found(self):
        """测试记录不存在的会话"""
        result = self.log_service.record_answer("session_unknown", is_correct=True)
        
        assert result is False

    def test_get_session_detail(self):
        """测试获取会话详情"""
        session_id = self.log_service.start_study_session()
        
        detail = self.log_service.get_session_detail(session_id)
        
        assert detail is not None
        assert detail["session_id"] == session_id

    def test_get_session_detail_not_found(self):
        """测试获取不存在的会话详情"""
        detail = self.log_service.get_session_detail("session_unknown")
        
        assert detail is None

    def test_get_daily_stats(self):
        """测试获取每日统计"""
        self.log_service.logs = {
            "study_sessions": [],
            "daily_stats": {
                "2026-06-17": {
                    "total_sessions": 2,
                    "total_duration": 1800,
                    "total_questions": 30,
                    "total_correct": 24,
                    "total_wrong": 6,
                    "sessions": []
                }
            }
        }
        
        stats = self.log_service.get_daily_stats("2026-06-17")
        
        assert stats["date"] == "2026-06-17"
        assert stats["total_sessions"] == 2
        assert stats["total_duration"] == 1800
        assert stats["total_questions"] == 30
        assert stats["accuracy"] == 80.0
        assert stats["duration_hours"] == 0.5

    def test_get_daily_stats_empty(self):
        """测试获取空的每日统计"""
        stats = self.log_service.get_daily_stats("2026-06-17")
        
        assert stats["date"] == "2026-06-17"
        assert stats["total_sessions"] == 0
        assert stats["total_questions"] == 0
        assert stats["accuracy"] == 0

    def test_get_weekly_stats(self):
        """测试获取周统计"""
        self.log_service.logs = {
            "study_sessions": [],
            "daily_stats": {
                "2026-06-15": {"total_duration": 3600, "total_questions": 50, "total_correct": 40},
                "2026-06-16": {"total_duration": 1800, "total_questions": 30, "total_correct": 24},
            }
        }
        
        weekly = self.log_service.get_weekly_stats("2026-06-15")
        
        assert weekly["week_start"] == "2026-06-15"
        assert len(weekly["days"]) == 7
        assert weekly["summary"]["total_duration"] == 5400
        assert weekly["summary"]["total_questions"] == 80
        assert weekly["summary"]["accuracy"] == 80.0

    def test_get_monthly_stats(self):
        """测试获取月统计"""
        self.log_service.logs = {
            "study_sessions": [],
            "daily_stats": {
                "2026-06-01": {"total_duration": 3600, "total_questions": 50, "total_correct": 40},
                "2026-06-15": {"total_duration": 1800, "total_questions": 30, "total_correct": 24},
            }
        }
        
        monthly = self.log_service.get_monthly_stats(2026, 6)
        
        assert monthly["year"] == 2026
        assert monthly["month"] == 6
        assert len(monthly["days"]) == 30
        assert monthly["summary"]["total_duration"] == 5400
        assert monthly["summary"]["study_days"] == 2

    def test_get_study_trend(self):
        """测试获取学习趋势"""
        trend = self.log_service.get_study_trend(days=7)
        
        assert len(trend) == 7
        for day in trend:
            assert "date" in day
            assert "duration" in day
            assert "questions" in day

    def test_get_subject_stats(self):
        """测试获取科目统计"""
        self.log_service.logs = {
            "study_sessions": [],
            "daily_stats": {
                "2026-06-17": {
                    "sessions": [
                        {"subject": "民法", "duration": 3600, "questions": 50, "correct": 40},
                        {"subject": "刑法", "duration": 1800, "questions": 30, "correct": 24},
                    ]
                }
            }
        }
        
        subject_stats = self.log_service.get_subject_stats(days=1)
        
        assert "民法" in subject_stats
        assert "刑法" in subject_stats
        assert subject_stats["民法"]["total_questions"] == 50
        assert subject_stats["民法"]["accuracy"] == 80.0

    def test_get_total_stats(self):
        """测试获取总体统计"""
        self.log_service.logs = {
            "study_sessions": [
                {"start_time": "2026-06-10 09:00:00", "end_time": "2026-06-10 09:30:00"},
                {"start_time": "2026-06-17 10:00:00", "end_time": "2026-06-17 11:00:00"},
            ],
            "daily_stats": {
                "2026-06-10": {"total_duration": 1800, "total_questions": 30, "total_correct": 24},
                "2026-06-17": {"total_duration": 3600, "total_questions": 60, "total_correct": 54},
            }
        }
        
        total = self.log_service.get_total_stats()
        
        assert total["total_sessions"] == 2
        assert total["total_duration"] == 5400
        assert total["total_questions"] == 90
        assert total["overall_accuracy"] == 86.7
        assert total["first_study_date"] == "2026-06-10"
        assert total["last_study_date"] == "2026-06-17"
        assert total["study_days"] == 2

    def test_add_session_note(self):
        """测试添加会话笔记"""
        session_id = self.log_service.start_study_session()
        
        result = self.log_service.add_session_note(session_id, "这是一条笔记")
        
        assert result is True
        assert len(self.log_service.logs["study_sessions"][0]["notes"]) == 1
        assert self.log_service.logs["study_sessions"][0]["notes"][0]["content"] == "这是一条笔记"

    def test_add_session_note_not_found(self):
        """测试添加不存在的会话笔记"""
        result = self.log_service.add_session_note("session_unknown", "笔记")
        
        assert result is False

    def test_get_summary_statistics(self):
        """测试获取摘要统计"""
        self.log_service.logs = {
            "study_sessions": [],
            "daily_stats": {
                "2026-06-17": {"total_duration": 3600, "total_questions": 50, "total_correct": 40},
            }
        }
        self.mock_pm.get_wrong_count.return_value = 10
        
        summary = self.log_service.get_summary_statistics()
        
        assert summary["total_study_time"] == 60
        assert summary["total_correct"] == 40
        assert summary["total_wrong"] == 10
        assert summary["accuracy_rate"] == 80.0
        assert summary["study_days"] == 1

    def test_get_weekly_trend(self):
        """测试获取周趋势"""
        trend = self.log_service.get_weekly_trend()
        
        assert len(trend) == 7
        for date in trend:
            assert isinstance(trend[date], (int, float))

    def test_get_subject_statistics(self):
        """测试获取科目统计"""
        self.log_service.logs = {
            "study_sessions": [
                {"subject": "民法", "correct_count": 40, "wrong_count": 10},
                {"subject": "刑法", "correct_count": 24, "wrong_count": 6},
            ],
            "daily_stats": {}
        }
        
        stats = self.log_service.get_subject_statistics()
        
        assert "民法" in stats
        assert stats["民法"]["correct"] == 40
        assert stats["民法"]["wrong"] == 10
        assert stats["民法"]["accuracy"] == 80.0

    def test_get_recent_sessions(self):
        """测试获取最近会话"""
        self.log_service.logs = {
            "study_sessions": [
                {"session_type": "practice", "subject": "民法", "start_time": "2026-06-15", "duration": 3600, "questions_answered": 50, "correct_count": 40, "wrong_count": 10},
                {"session_type": "review", "subject": "刑法", "start_time": "2026-06-17", "duration": 1800, "questions_answered": 30, "correct_count": 24, "wrong_count": 6},
            ],
            "daily_stats": {}
        }
        
        recent = self.log_service.get_recent_sessions(limit=2)
        
        assert len(recent) == 2
        assert recent[0]["subject"] == "刑法"
        assert recent[1]["subject"] == "民法"