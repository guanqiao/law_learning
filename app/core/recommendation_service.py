import random
from typing import List, Dict, Any, Optional


class RecommendationService:
    """智能推荐服务 - 根据错题数据推荐个性化学习内容"""

    def __init__(self, data_manager, progress_manager, analysis_service):
        """
        :param data_manager: DataManager 实例
        :param progress_manager: ProgressManager 实例
        :param analysis_service: AnalysisService 实例
        """
        self.data_manager = data_manager
        self.progress_manager = progress_manager
        self.analysis_service = analysis_service

    def recommend_focus_questions(self, count: int = 10, subject: Optional[str] = None) -> List[Dict]:
        """
        根据错题情况推荐重点练习题目
        :param count: 推荐题目数量
        :param subject: 科目名称，None表示全部科目
        :return: 推荐题目列表
        """
        weak_points = self.analysis_service.get_weakest_knowledge_points(limit=5)
        recommended = []
        seen = set()

        wrong_questions = self.progress_manager.get_wrong_questions(subject)
        for wq in wrong_questions:
            q_key = f"{wq.get('subject', '')}_{wq.get('id', 0)}"
            seen.add(q_key)

        for wp in weak_points:
            kp = wp.get("knowledge_point")
            subject = wp.get("subject")
            if kp and subject:
                questions = self.data_manager.get_questions(subject)
                for q in questions:
                    if q.get("knowledge_point") == kp:
                        q_key = f"{q.get('subject', '')}_{q.get('id', 0)}"
                        if q_key not in seen:
                            q_copy = dict(q)
                            q_copy["subject"] = subject
                            q_copy["recommend_reason"] = f"薄弱知识点: {kp}"
                            recommended.append(q_copy)
                            seen.add(q_key)
                            if len(recommended) >= count:
                                return recommended

        if len(recommended) < count:
            all_questions = self.data_manager.get_questions(subject)
            remaining = count - len(recommended)
            available = [
                q for q in all_questions
                if f"{q.get('subject', '')}_{q.get('id', 0)}" not in seen
            ]
            if available:
                selected = random.sample(available, min(remaining, len(available)))
                for q in selected:
                    q_copy = dict(q)
                    q_copy["recommend_reason"] = "随机推荐"
                    recommended.append(q_copy)

        return recommended

    def recommend_knowledge_point_review(self, subject: Optional[str] = None, limit: int = 5) -> List[Dict]:
        """
        根据薄弱知识点推荐复习内容
        :param subject: 科目名称，None表示全部科目
        :param limit: 返回数量限制
        :return: 知识点复习推荐列表
        """
        weak_points = self.analysis_service.get_weakest_knowledge_points(limit=limit)
        recommended = []

        for wp in weak_points:
            kp = wp.get("knowledge_point")
            subj = wp.get("subject")
            wrong_count = wp.get("wrong_count", 0)

            knowledge_points = self.data_manager.get_knowledge_points(subj)
            kp_detail = None
            for kp_data in knowledge_points:
                if kp_data.get("title") == kp:
                    kp_detail = kp_data
                    break

            recommended.append({
                "knowledge_point": kp,
                "subject": subj,
                "wrong_count": wrong_count,
                "priority": self._calculate_priority(wrong_count),
                "detail": kp_detail,
                "related_questions_count": self._count_related_questions(kp, subj)
            })

        if subject:
            recommended = [r for r in recommended if r["subject"] == subject]

        recommended.sort(key=lambda x: x["priority"], reverse=True)
        return recommended[:limit]

    def _calculate_priority(self, wrong_count: int) -> int:
        """计算优先级（1-5级）"""
        if wrong_count >= 5:
            return 5
        elif wrong_count >= 3:
            return 4
        elif wrong_count >= 2:
            return 3
        elif wrong_count >= 1:
            return 2
        else:
            return 1

    def _count_related_questions(self, knowledge_point: str, subject: str) -> int:
        """统计某知识点的相关题目数量"""
        questions = self.data_manager.get_questions(subject)
        return sum(1 for q in questions if q.get("knowledge_point") == knowledge_point)

    def generate_daily_recommendation(self) -> Dict[str, Any]:
        """
        生成每日学习推荐
        :return: 推荐内容字典
        """
        weak_subjects = self.analysis_service.get_weakest_subjects(limit=2)
        weak_kps = self.analysis_service.get_weakest_knowledge_points(limit=3)
        focus_questions = self.recommend_focus_questions(count=10)

        return {
            "focus_subjects": weak_subjects,
            "weak_knowledge_points": weak_kps,
            "practice_questions": focus_questions,
            "review_knowledge_points": self.recommend_knowledge_point_review(limit=3),
            "learning_tips": self._generate_learning_tips(weak_kps)
        }

    def _generate_learning_tips(self, weak_kps: List[Dict]) -> List[str]:
        """根据薄弱知识点生成学习建议"""
        tips = []
        if weak_kps:
            tips.append(f"今日重点复习 {len(weak_kps)} 个薄弱知识点")
            for wp in weak_kps[:2]:
                tips.append(f"- {wp.get('subject')}: {wp.get('knowledge_point')}")
            tips.append("建议先复习知识点内容，再进行针对性练习")
        else:
            tips.append("暂无明显薄弱知识点，继续保持！")
            tips.append("建议进行混合练习巩固所学")
        return tips

    def recommend_by_knowledge_point(self, knowledge_point: str, count: int = 5) -> List[Dict]:
        """
        根据知识点推荐练习题目
        :param knowledge_point: 知识点名称
        :param count: 推荐数量
        :return: 题目列表
        """
        all_questions = self.data_manager.get_questions()
        related = [
            q for q in all_questions
            if q.get("knowledge_point") == knowledge_point
        ]
        random.shuffle(related)
        return related[:count]

    def get_personalized_plan(self) -> Dict[str, Any]:
        """
        获取个性化学习计划建议
        :return: 学习计划建议
        """
        analysis = self.analysis_service.analyze_wrong_questions()
        summary = analysis["overall_summary"]
        weak_kps = analysis["weak_points"]
        subject_stats = analysis["subject_stats"]

        plan = {
            "current_status": summary,
            "weak_points": weak_kps[:3],
            "recommendations": []
        }

        if summary["total_wrong"] > 0:
            plan["recommendations"].append({
                "type": "review",
                "title": "复习错题",
                "description": f"您有 {summary['total_wrong']} 道错题需要复习",
                "action": "开始错题复习"
            })

        if weak_kps:
            plan["recommendations"].append({
                "type": "focus",
                "title": "重点突破",
                "description": f"识别到 {len(weak_kps)} 个薄弱知识点，建议优先复习",
                "action": "查看薄弱知识点"
            })

        for subject, stats in subject_stats.items():
            if stats["count"] >= 3:
                plan["recommendations"].append({
                    "type": "practice",
                    "title": f"{subject}强化练习",
                    "description": f"{subject}有 {stats['count']} 道错题，建议增加练习",
                    "action": f"开始{subject}练习"
                })

        if not plan["recommendations"]:
            plan["recommendations"].append({
                "type": "maintain",
                "title": "保持学习",
                "description": "暂无明显薄弱环节，建议进行常规练习巩固",
                "action": "开始随机练习"
            })

        return plan