import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional


class LearningLogService:
    """学习日志服务 - 记录和分析学习行为"""

    def __init__(self, progress_manager):
        """
        :param progress_manager: ProgressManager 实例
        """
        self.progress_manager = progress_manager
        self.log_file = os.path.join(progress_manager.get_data_dir(), "learning_logs.json")
        self.logs = self._load_logs()

    def _load_logs(self) -> Dict[str, Any]:
        """加载学习日志数据"""
        return self.progress_manager._load_json(self.log_file, default={
            "study_sessions": [],
            "daily_stats": {}
        })

    def _save_logs(self):
        """保存学习日志数据"""
        self.progress_manager._save_json(self.log_file, self.logs)

    def start_study_session(self, subject: Optional[str] = None, session_type: str = "practice") -> str:
        """
        开始学习会话
        :param subject: 学习科目
        :param session_type: 会话类型 (practice, review, wrong, exam, knowledge)
        :return: 会话ID
        """
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        session = {
            "session_id": session_id,
            "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "end_time": None,
            "subject": subject,
            "session_type": session_type,
            "questions_answered": 0,
            "correct_count": 0,
            "wrong_count": 0,
            "duration": 0,
            "notes": []
        }
        self.logs["study_sessions"].append(session)
        self._save_logs()
        return session_id

    def end_study_session(self, session_id: str):
        """
        结束学习会话
        :param session_id: 会话ID
        """
        for session in self.logs["study_sessions"]:
            if session.get("session_id") == session_id:
                start_time = datetime.strptime(session["start_time"], "%Y-%m-%d %H:%M:%S")
                end_time = datetime.now()
                session["end_time"] = end_time.strftime("%Y-%m-%d %H:%M:%S")
                session["duration"] = int((end_time - start_time).total_seconds())
                self._update_daily_stats(session)
                self._save_logs()
                return True
        return False

    def record_answer(self, session_id: str, is_correct: bool):
        """
        记录答题结果
        :param session_id: 会话ID
        :param is_correct: 是否正确
        """
        for session in self.logs["study_sessions"]:
            if session.get("session_id") == session_id:
                session["questions_answered"] += 1
                if is_correct:
                    session["correct_count"] += 1
                else:
                    session["wrong_count"] += 1
                self._save_logs()
                return True
        return False

    def _update_daily_stats(self, session: Dict):
        """更新每日统计"""
        date = session["start_time"][:10]
        if date not in self.logs["daily_stats"]:
            self.logs["daily_stats"][date] = {
                "total_sessions": 0,
                "total_duration": 0,
                "total_questions": 0,
                "total_correct": 0,
                "total_wrong": 0,
                "sessions": []
            }

        daily = self.logs["daily_stats"][date]
        daily["total_sessions"] += 1
        daily["total_duration"] += session.get("duration", 0)
        daily["total_questions"] += session.get("questions_answered", 0)
        daily["total_correct"] += session.get("correct_count", 0)
        daily["total_wrong"] += session.get("wrong_count", 0)
        daily["sessions"].append({
            "session_id": session["session_id"],
            "type": session["session_type"],
            "subject": session["subject"],
            "duration": session.get("duration", 0),
            "questions": session.get("questions_answered", 0),
            "correct": session.get("correct_count", 0)
        })

    def get_session_detail(self, session_id: str) -> Optional[Dict]:
        """
        获取会话详情
        :param session_id: 会话ID
        :return: 会话详情
        """
        for session in self.logs["study_sessions"]:
            if session.get("session_id") == session_id:
                return session
        return None

    def get_today_stats(self) -> Dict[str, Any]:
        """获取今日学习统计"""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.get_daily_stats(today)

    def get_daily_stats(self, date: str) -> Dict[str, Any]:
        """
        获取指定日期的学习统计
        :param date: 日期 (YYYY-MM-DD)
        :return: 统计数据
        """
        stats = self.logs["daily_stats"].get(date, {})
        total_questions = stats.get("total_questions", 0)
        
        return {
            "date": date,
            "total_sessions": stats.get("total_sessions", 0),
            "total_duration": stats.get("total_duration", 0),
            "total_questions": total_questions,
            "total_correct": stats.get("total_correct", 0),
            "total_wrong": stats.get("total_wrong", 0),
            "accuracy": round((stats.get("total_correct", 0) / total_questions) * 100, 1) if total_questions > 0 else 0,
            "duration_hours": round(stats.get("total_duration", 0) / 3600, 1),
            "sessions": stats.get("sessions", [])
        }

    def get_weekly_stats(self, week_start: Optional[str] = None) -> Dict[str, Any]:
        """
        获取周学习统计
        :param week_start: 周起始日期
        :return: 周统计数据
        """
        if week_start is None:
            today = datetime.now()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")

        start_date = datetime.strptime(week_start, "%Y-%m-%d")
        week_stats = {
            "week_start": week_start,
            "days": [],
            "summary": {}
        }

        total_duration = 0
        total_questions = 0
        total_correct = 0

        for i in range(7):
            date = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
            daily = self.get_daily_stats(date)
            week_stats["days"].append({
                "date": date,
                "weekday": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][i],
                "duration": daily["total_duration"],
                "questions": daily["total_questions"],
                "accuracy": daily["accuracy"]
            })
            total_duration += daily["total_duration"]
            total_questions += daily["total_questions"]
            total_correct += daily["total_correct"]

        week_stats["summary"] = {
            "total_duration": total_duration,
            "total_questions": total_questions,
            "total_correct": total_correct,
            "accuracy": round((total_correct / total_questions) * 100, 1) if total_questions > 0 else 0,
            "duration_hours": round(total_duration / 3600, 1),
            "avg_daily_duration": round(total_duration / 7, 0),
            "avg_daily_questions": round(total_questions / 7, 1)
        }

        return week_stats

    def get_monthly_stats(self, year: int, month: int) -> Dict[str, Any]:
        """
        获取月学习统计
        :param year: 年份
        :param month: 月份 (1-12)
        :return: 月统计数据
        """
        month_stats = {
            "year": year,
            "month": month,
            "days": [],
            "summary": {}
        }

        total_duration = 0
        total_questions = 0
        total_correct = 0

        days_in_month = (datetime(year, month + 1, 1) - datetime(year, month, 1)).days
        for day in range(1, days_in_month + 1):
            date = f"{year}-{month:02d}-{day:02d}"
            daily = self.get_daily_stats(date)
            month_stats["days"].append({
                "date": date,
                "duration": daily["total_duration"],
                "questions": daily["total_questions"],
                "accuracy": daily["accuracy"]
            })
            total_duration += daily["total_duration"]
            total_questions += daily["total_questions"]
            total_correct += daily["total_correct"]

        month_stats["summary"] = {
            "total_duration": total_duration,
            "total_questions": total_questions,
            "total_correct": total_correct,
            "accuracy": round((total_correct / total_questions) * 100, 1) if total_questions > 0 else 0,
            "duration_hours": round(total_duration / 3600, 1),
            "study_days": sum(1 for d in month_stats["days"] if d["duration"] > 0),
            "avg_daily_duration": round(total_duration / days_in_month, 0)
        }

        return month_stats

    def get_study_trend(self, days: int = 30) -> List[Dict]:
        """
        获取学习趋势数据
        :param days: 天数
        :return: 趋势数据列表
        """
        trend = []
        today = datetime.now()

        for i in range(days - 1, -1, -1):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            daily = self.get_daily_stats(date)
            trend.append({
                "date": date,
                "duration": daily["total_duration"],
                "questions": daily["total_questions"],
                "accuracy": daily["accuracy"]
            })

        return trend

    def get_subject_stats(self, days: int = 30) -> Dict[str, Dict]:
        """
        获取各科目学习统计
        :param days: 天数
        :return: 科目统计字典
        """
        subject_stats = {}
        today = datetime.now()

        for i in range(days):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            daily = self.logs["daily_stats"].get(date, {})
            for session in daily.get("sessions", []):
                subject = session.get("subject", "未知科目")
                if subject not in subject_stats:
                    subject_stats[subject] = {
                        "total_sessions": 0,
                        "total_duration": 0,
                        "total_questions": 0,
                        "total_correct": 0
                    }
                subject_stats[subject]["total_sessions"] += 1
                subject_stats[subject]["total_duration"] += session.get("duration", 0)
                subject_stats[subject]["total_questions"] += session.get("questions", 0)
                subject_stats[subject]["total_correct"] += session.get("correct", 0)

        for subject, stats in subject_stats.items():
            total_questions = stats["total_questions"]
            stats["accuracy"] = round((stats["total_correct"] / total_questions) * 100, 1) if total_questions > 0 else 0
            stats["duration_hours"] = round(stats["total_duration"] / 3600, 1)

        return subject_stats

    def get_total_stats(self) -> Dict[str, Any]:
        """获取总体学习统计"""
        total_sessions = len(self.logs["study_sessions"])
        total_duration = 0
        total_questions = 0
        total_correct = 0

        for date, stats in self.logs["daily_stats"].items():
            total_duration += stats.get("total_duration", 0)
            total_questions += stats.get("total_questions", 0)
            total_correct += stats.get("total_correct", 0)

        first_session = None
        last_session = None
        for session in self.logs["study_sessions"]:
            if session.get("end_time"):
                if first_session is None or session["start_time"] < first_session:
                    first_session = session["start_time"]
                if last_session is None or session["end_time"] > last_session:
                    last_session = session["end_time"]

        return {
            "total_sessions": total_sessions,
            "total_duration": total_duration,
            "total_duration_hours": round(total_duration / 3600, 1),
            "total_questions": total_questions,
            "total_correct": total_correct,
            "overall_accuracy": round((total_correct / total_questions) * 100, 1) if total_questions > 0 else 0,
            "first_study_date": first_session[:10] if first_session else None,
            "last_study_date": last_session[:10] if last_session else None,
            "study_days": len(self.logs["daily_stats"])
        }

    def add_session_note(self, session_id: str, note: str):
        """
        添加会话笔记
        :param session_id: 会话ID
        :param note: 笔记内容
        """
        for session in self.logs["study_sessions"]:
            if session.get("session_id") == session_id:
                session.setdefault("notes", []).append({
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "content": note
                })
                self._save_logs()
                return True
        return False

    def get_summary_statistics(self) -> Dict[str, Any]:
        """获取摘要统计信息"""
        total_stats = self.get_total_stats()
        wrong_count = self.progress_manager.get_wrong_count()
        streak_days = self._calculate_streak_days()
        
        total_questions = total_stats["total_questions"]
        total_correct = total_stats["total_correct"]
        total_wrong = total_questions - total_correct
        
        return {
            "total_study_time": round(total_stats["total_duration"] / 60, 0),
            "total_correct": total_correct,
            "total_wrong": total_wrong,
            "accuracy_rate": round((total_correct / total_questions) * 100, 1) if total_questions > 0 else 0,
            "study_days": total_stats["study_days"],
            "streak_days": streak_days
        }

    def get_weekly_trend(self) -> Dict[str, int]:
        """获取近7天学习趋势（分钟数）"""
        trend = {}
        today = datetime.now()
        
        for i in range(6, -1, -1):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            daily = self.get_daily_stats(date)
            trend[date] = round(daily["total_duration"] / 60, 0)
        
        return trend

    def get_subject_statistics(self) -> Dict[str, Dict]:
        """获取科目统计"""
        subject_stats = {}
        
        for session in self.logs["study_sessions"]:
            subject = session.get("subject", "未知科目")
            if subject not in subject_stats:
                subject_stats[subject] = {
                    "correct": 0,
                    "wrong": 0
                }
            subject_stats[subject]["correct"] += session.get("correct_count", 0)
            subject_stats[subject]["wrong"] += session.get("wrong_count", 0)
        
        for subject, stats in subject_stats.items():
            total = stats["correct"] + stats["wrong"]
            stats["accuracy"] = round((stats["correct"] / total) * 100, 1) if total > 0 else 0
        
        return subject_stats

    def get_recent_sessions(self, limit: int = 10) -> List[Dict]:
        """获取最近学习会话"""
        sessions = self.logs["study_sessions"][-limit:]
        sessions.reverse()
        
        result = []
        for session in sessions:
            result.append({
                "type": session.get("session_type", "practice"),
                "subject": session.get("subject", ""),
                "start_time": session.get("start_time", ""),
                "duration": round(session.get("duration", 0) / 60, 0),
                "questions_answered": session.get("questions_answered", 0),
                "correct_count": session.get("correct_count", 0),
                "wrong_count": session.get("wrong_count", 0)
            })
        
        return result

    def _calculate_streak_days(self) -> int:
        """计算连续学习天数"""
        streak = 0
        today = datetime.now()
        
        for i in range(0, 365):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in self.logs["daily_stats"]:
                if self.logs["daily_stats"][date].get("total_duration", 0) > 0:
                    streak += 1
                else:
                    break
            else:
                break
        
        return streak