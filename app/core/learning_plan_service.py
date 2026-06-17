import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional


class LearningPlanService:
    """学习计划服务 - 生成和管理学习计划"""

    def __init__(self, data_manager, progress_manager, analysis_service):
        """
        :param data_manager: DataManager 实例
        :param progress_manager: ProgressManager 实例
        :param analysis_service: AnalysisService 实例
        """
        self.data_manager = data_manager
        self.progress_manager = progress_manager
        self.analysis_service = analysis_service

        self.plan_file = os.path.join(progress_manager.get_data_dir(), "learning_plan.json")
        self.plans = self._load_plans()

    def _load_plans(self) -> Dict[str, Any]:
        """加载学习计划数据"""
        return self.progress_manager._load_json(self.plan_file, default={
            "daily_plans": [],
            "goals": {}
        })

    def _save_plans(self):
        """保存学习计划数据"""
        self.progress_manager._save_json(self.plan_file, self.plans)

    def set_learning_goal(self, goal_type: str, target: int, deadline: str = None):
        """
        设置学习目标
        :param goal_type: 目标类型 (daily_questions, weekly_questions, total_questions)
        :param target: 目标值
        :param deadline: 截止日期 (YYYY-MM-DD)
        """
        self.plans["goals"][goal_type] = {
            "target": target,
            "deadline": deadline,
            "created_at": datetime.now().strftime("%Y-%m-%d"),
            "current": self._get_current_progress(goal_type)
        }
        self._save_plans()

    def _get_current_progress(self, goal_type: str) -> int:
        """获取当前进度"""
        if goal_type == "daily_questions":
            today = datetime.now().strftime("%Y-%m-%d")
            history = self.progress_manager.get_exam_history()
            return sum(e.get("question_count", 0) for e in history if e.get("timestamp", "").startswith(today))
        elif goal_type == "total_questions":
            return self.progress_manager.get_overall_progress().get("total_completed", 0)
        else:
            return self.progress_manager.get_overall_progress().get("total_completed", 0)

    def get_goals(self) -> Dict[str, Any]:
        """获取所有学习目标"""
        for goal_type, goal in self.plans["goals"].items():
            goal["current"] = self._get_current_progress(goal_type)
            if goal.get("target", 0) > 0:
                goal["progress_percent"] = min(100, round((goal["current"] / goal["target"]) * 100, 1))
            else:
                goal["progress_percent"] = 0
        return self.plans["goals"]

    def generate_daily_plan(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        生成每日学习计划
        :param date: 日期 (YYYY-MM-DD)，默认为今天
        :return: 学习计划
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        existing_plan = self._get_existing_plan(date)
        if existing_plan:
            return existing_plan

        analysis = self.analysis_service.analyze_wrong_questions()
        weak_points = analysis["weak_points"]
        subject_stats = analysis["subject_stats"]

        plan = {
            "date": date,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tasks": [],
            "status": "pending",
            "completed_tasks": []
        }

        if weak_points:
            plan["tasks"].append({
                "id": f"review_{date}_1",
                "type": "review",
                "title": "复习薄弱知识点",
                "description": f"复习 {len(weak_points)} 个薄弱知识点",
                "items": [wp["knowledge_point"] for wp in weak_points[:3]],
                "duration": 30,
                "priority": "high"
            })

        if weak_points:
            plan["tasks"].append({
                "id": f"practice_{date}_1",
                "type": "practice",
                "title": "薄弱知识点练习",
                "description": "针对薄弱知识点进行专项练习",
                "knowledge_points": [wp["knowledge_point"] for wp in weak_points[:3]],
                "question_count": min(10, len(weak_points) * 3),
                "duration": 20,
                "priority": "high"
            })

        wrong_count = analysis["overall_summary"]["total_wrong"]
        if wrong_count > 0:
            plan["tasks"].append({
                "id": f"wrong_{date}_1",
                "type": "wrong",
                "title": "复习错题",
                "description": f"复习 {min(10, wrong_count)} 道错题",
                "question_count": min(10, wrong_count),
                "duration": 20,
                "priority": "medium"
            })

        for subject, stats in subject_stats.items():
            if stats["count"] >= 3:
                plan["tasks"].append({
                    "id": f"subject_{subject}_{date}",
                    "type": "subject",
                    "title": f"{subject}强化练习",
                    "description": f"{subject}有较多错题，建议加强练习",
                    "subject": subject,
                    "question_count": 5,
                    "duration": 15,
                    "priority": "medium"
                })

        plan["tasks"].append({
            "id": f"random_{date}_1",
            "type": "random",
            "title": "综合练习",
            "description": "随机练习巩固所学",
            "question_count": 10,
            "duration": 15,
            "priority": "low"
        })

        self.plans["daily_plans"].append(plan)
        self._save_plans()

        return plan

    def _get_existing_plan(self, date: str) -> Optional[Dict]:
        """获取已存在的每日计划"""
        for plan in self.plans["daily_plans"]:
            if plan.get("date") == date:
                return plan
        return None

    def mark_task_completed(self, date: str, task_id: str):
        """
        标记任务完成
        :param date: 日期
        :param task_id: 任务ID
        """
        plan = self._get_existing_plan(date)
        if plan:
            if task_id not in plan.get("completed_tasks", []):
                plan["completed_tasks"].append(task_id)
                self._save_plans()

    def get_plan_status(self, date: str) -> Dict[str, Any]:
        """
        获取计划完成状态
        :param date: 日期
        :return: 状态信息
        """
        plan = self._get_existing_plan(date)
        if not plan:
            return {"date": date, "total_tasks": 0, "completed_tasks": 0, "progress": 0}

        total = len(plan.get("tasks", []))
        completed = len(plan.get("completed_tasks", []))
        progress = round((completed / total) * 100, 1) if total > 0 else 0

        return {
            "date": date,
            "total_tasks": total,
            "completed_tasks": completed,
            "progress": progress,
            "status": "completed" if progress == 100 else "in_progress"
        }

    def get_weekly_plan(self, week_start: Optional[str] = None) -> Dict[str, Any]:
        """
        获取周学习计划
        :param week_start: 周起始日期
        :return: 周计划
        """
        if week_start is None:
            today = datetime.now()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")

        start_date = datetime.strptime(week_start, "%Y-%m-%d")
        plan = {
            "week_start": week_start,
            "days": [],
            "summary": {}
        }

        for i in range(7):
            date = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
            daily_plan = self._get_existing_plan(date)
            status = self.get_plan_status(date)
            plan["days"].append({
                "date": date,
                "weekday": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][i],
                "has_plan": daily_plan is not None,
                "status": status
            })

        plan["summary"] = {
            "total_tasks": sum(d["status"]["total_tasks"] for d in plan["days"]),
            "completed_tasks": sum(d["status"]["completed_tasks"] for d in plan["days"]),
            "avg_progress": round(sum(d["status"]["progress"] for d in plan["days"]) / 7, 1)
        }

        return plan

    def get_plan_history(self, days: int = 7) -> List[Dict]:
        """
        获取近期学习计划历史
        :param days: 天数
        :return: 历史记录列表
        """
        history = []
        today = datetime.now()

        for i in range(days):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            status = self.get_plan_status(date)
            history.append(status)

        return history

    def reset_plan(self, date: str):
        """
        重置某天的计划
        :param date: 日期
        """
        self.plans["daily_plans"] = [
            plan for plan in self.plans["daily_plans"]
            if plan.get("date") != date
        ]
        self._save_plans()

    def get_plan_for_weak_points(self, knowledge_points: List[str]) -> Dict[str, Any]:
        """
        根据薄弱知识点生成专项学习计划
        :param knowledge_points: 知识点列表
        :return: 专项学习计划
        """
        plan = {
            "type": "focus",
            "knowledge_points": knowledge_points,
            "tasks": [],
            "estimated_duration": 0
        }

        for kp in knowledge_points:
            plan["tasks"].append({
                "type": "review",
                "title": f"复习知识点: {kp}",
                "knowledge_point": kp,
                "duration": 15
            })

            related_count = sum(
                1 for q in self.data_manager.get_questions()
                if q.get("knowledge_point") == kp
            )
            plan["tasks"].append({
                "type": "practice",
                "title": f"{kp}专项练习",
                "knowledge_point": kp,
                "question_count": min(5, related_count),
                "duration": 10
            })

            plan["estimated_duration"] += 25

        return plan