from collections import defaultdict
from typing import List, Dict, Any, Optional


class AnalysisService:
    """错题分析服务 - 提供统计分析和薄弱知识点识别功能"""

    def __init__(self, progress_manager):
        """
        :param progress_manager: ProgressManager 实例
        """
        self.progress_manager = progress_manager

    def analyze_wrong_questions(self, subject: Optional[str] = None) -> Dict[str, Any]:
        """
        全面分析错题数据
        :param subject: 科目名称，None表示全部科目
        :return: 分析结果字典
        """
        wrong_questions = self.progress_manager.get_wrong_questions(subject)
        
        return {
            "subject_stats": self._get_subject_stats(wrong_questions),
            "chapter_stats": self._get_chapter_stats(wrong_questions),
            "knowledge_point_stats": self._get_knowledge_point_stats(wrong_questions),
            "weak_points": self._identify_weak_points(wrong_questions),
            "overall_summary": self._get_overall_summary(wrong_questions)
        }

    def _get_subject_stats(self, wrong_questions: List[Dict]) -> Dict[str, Dict]:
        """统计各科目错题数量和占比"""
        stats = {}
        total = len(wrong_questions)
        
        for wq in wrong_questions:
            subject = wq.get("subject", "未知科目")
            if subject not in stats:
                stats[subject] = {"count": 0, "percentage": 0}
            stats[subject]["count"] += 1
        
        for subject in stats:
            stats[subject]["percentage"] = round((stats[subject]["count"] / total) * 100, 1) if total > 0 else 0
        
        return dict(sorted(stats.items(), key=lambda x: x[1]["count"], reverse=True))

    def _get_chapter_stats(self, wrong_questions: List[Dict]) -> Dict[str, Dict]:
        """统计各章节错题数量"""
        stats = {}
        
        for wq in wrong_questions:
            subject = wq.get("subject", "未知科目")
            chapter = wq.get("chapter", "未知章节")
            key = f"{subject}_{chapter}"
            
            if key not in stats:
                stats[key] = {
                    "subject": subject,
                    "chapter": chapter,
                    "count": 0
                }
            stats[key]["count"] += 1
        
        return dict(sorted(stats.items(), key=lambda x: x[1]["count"], reverse=True))

    def _get_knowledge_point_stats(self, wrong_questions: List[Dict]) -> Dict[str, Dict]:
        """统计各知识点错题数量"""
        stats = {}
        
        for wq in wrong_questions:
            kp = wq.get("knowledge_point", "未知知识点")
            subject = wq.get("subject", "未知科目")
            
            if kp not in stats:
                stats[kp] = {
                    "subject": subject,
                    "count": 0
                }
            stats[kp]["count"] += 1
        
        return dict(sorted(stats.items(), key=lambda x: x[1]["count"], reverse=True))

    def _identify_weak_points(self, wrong_questions: List[Dict], threshold: int = 2) -> List[Dict]:
        """
        识别薄弱知识点
        :param wrong_questions: 错题列表
        :param threshold: 错题数量阈值，超过此值视为薄弱点
        :return: 薄弱知识点列表，按错题数量降序排列
        """
        kp_stats = self._get_knowledge_point_stats(wrong_questions)
        
        weak_points = []
        for kp, info in kp_stats.items():
            if info["count"] >= threshold:
                weak_points.append({
                    "knowledge_point": kp,
                    "subject": info["subject"],
                    "wrong_count": info["count"],
                    "questions": [
                        wq for wq in wrong_questions 
                        if wq.get("knowledge_point") == kp
                    ]
                })
        
        weak_points.sort(key=lambda x: x["wrong_count"], reverse=True)
        return weak_points

    def _get_overall_summary(self, wrong_questions: List[Dict]) -> Dict[str, Any]:
        """获取总体统计摘要"""
        total_wrong = len(wrong_questions)
        subjects = set(wq.get("subject") for wq in wrong_questions)
        chapters = set(f"{wq.get('subject')}_{wq.get('chapter')}" for wq in wrong_questions)
        kps = set(wq.get("knowledge_point") for wq in wrong_questions)
        
        return {
            "total_wrong": total_wrong,
            "subject_count": len(subjects),
            "chapter_count": len(chapters),
            "knowledge_point_count": len(kps),
            "avg_wrong_per_kp": round(total_wrong / len(kps), 1) if kps else 0
        }

    def get_error_rate(self, subject: Optional[str] = None) -> Dict[str, float]:
        """
        计算各科目错误率
        :param subject: 科目名称，None表示全部科目
        :return: {subject: error_rate}
        """
        result = {}
        
        if subject:
            subjects = [subject]
        else:
            subjects = self.progress_manager.get_all_progress().keys()
        
        for subj in subjects:
            progress = self.progress_manager.get_subject_progress(subj)
            completed = progress.get("completed", 0)
            correct = progress.get("correct", 0)
            
            if completed > 0:
                error_rate = ((completed - correct) / completed) * 100
                result[subj] = round(error_rate, 1)
            else:
                result[subj] = 0.0
        
        return result

    def get_subject_wrong_detail(self, subject: str) -> Dict[str, Any]:
        """
        获取某科目的详细错题分析
        :param subject: 科目名称
        :return: 详细分析结果
        """
        wrong_questions = self.progress_manager.get_wrong_questions(subject)
        progress = self.progress_manager.get_subject_progress(subject)
        
        return {
            "subject": subject,
            "total_wrong": len(wrong_questions),
            "total_completed": progress.get("completed", 0),
            "total_correct": progress.get("correct", 0),
            "error_rate": self.get_error_rate(subject).get(subject, 0),
            "chapter_stats": self._get_chapter_stats(wrong_questions),
            "knowledge_point_stats": self._get_knowledge_point_stats(wrong_questions),
            "weak_points": self._identify_weak_points(wrong_questions)
        }

    def get_knowledge_point_wrong(self, knowledge_point: str) -> List[Dict]:
        """
        获取某个知识点的所有错题
        :param knowledge_point: 知识点名称
        :return: 错题列表
        """
        wrong_questions = self.progress_manager.get_wrong_questions()
        return [wq for wq in wrong_questions if wq.get("knowledge_point") == knowledge_point]

    def get_weakest_subjects(self, limit: int = 3) -> List[Dict]:
        """
        获取错误率最高的科目
        :param limit: 返回数量限制
        :return: 科目列表，按错误率降序排列
        """
        error_rates = self.get_error_rate()
        subjects_with_rate = [
            {"subject": subj, "error_rate": rate}
            for subj, rate in error_rates.items()
        ]
        subjects_with_rate.sort(key=lambda x: x["error_rate"], reverse=True)
        return subjects_with_rate[:limit]

    def get_weakest_knowledge_points(self, limit: int = 5) -> List[Dict]:
        """
        获取错题最多的知识点（薄弱知识点）
        :param limit: 返回数量限制
        :return: 知识点列表，按错题数量降序排列
        """
        wrong_questions = self.progress_manager.get_wrong_questions()
        kp_stats = self._get_knowledge_point_stats(wrong_questions)
        
        result = []
        for kp, info in kp_stats.items():
            result.append({
                "knowledge_point": kp,
                "subject": info["subject"],
                "wrong_count": info["count"]
            })
        
        result.sort(key=lambda x: x["wrong_count"], reverse=True)
        return result[:limit]