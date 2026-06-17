# -*- coding: utf-8 -*-
"""
数据管理 - 统一数据访问层
=====================
DataManager: 提供标准化的数据查询接口
- 支持动态数据源，可配置多个数据来源
- 从 app/data 模块加载内置题库、知识点、背诵卡片
- 提供按科目筛选、关键词搜索等查询方法
- 不负责用户数据的持久化（由 ProgressManager 处理）
"""

import random
from typing import List, Dict, Any, Optional

from app.data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS, SUBJECTS
from app.data.dynamic import (
    DataSourceManager,
    ConfigManager,
    QuestionCacheManager,
    VersionManager,
    Question,
    QuestionOption
)


class DataManager:
    """统一数据访问管理器"""

    def __init__(self, enable_dynamic: bool = True):
        """
        初始化数据管理器
        :param enable_dynamic: 是否启用动态数据源
        """
        # 静态数据（向后兼容）
        self._static_questions = QUESTIONS
        self._static_knowledge_points = KNOWLEDGE_POINTS
        self._static_memory_cards = MEMORY_CARDS
        self._static_subjects = SUBJECTS

        # 向后兼容属性
        self.questions = QUESTIONS
        self.knowledge_points = KNOWLEDGE_POINTS
        self.memory_cards = MEMORY_CARDS
        self.subjects = SUBJECTS

        # 动态数据源相关
        self._enable_dynamic = enable_dynamic
        self._config_manager = None
        self._data_source_manager = None
        self._cache_manager = None
        self._version_manager = None

        if enable_dynamic:
            self._init_dynamic_sources()

    def _init_dynamic_sources(self):
        """初始化动态数据源"""
        try:
            self._config_manager = ConfigManager()
            self._data_source_manager = self._config_manager.build_data_source_manager()
            self._cache_manager = QuestionCacheManager()
            self._version_manager = VersionManager()
            
            self._data_source_manager.load_all()
        except Exception:
            self._enable_dynamic = False

    def _get_dynamic_questions(self, subject: str = None) -> List[Dict[str, Any]]:
        """获取动态数据源的题目"""
        if not self._enable_dynamic or not self._data_source_manager:
            return []

        try:
            questions = self._data_source_manager.get_questions(subject)
            result = []
            for q in questions:
                q_dict = q.to_dict()
                q_dict["subject"] = q.subject
                result.append(q_dict)
            return result
        except Exception:
            return []

    def _get_dynamic_subjects(self) -> List[str]:
        """获取动态数据源的科目"""
        if not self._enable_dynamic or not self._data_source_manager:
            return []

        try:
            return self._data_source_manager.get_subjects()
        except Exception:
            return []

    # -------- 题库相关 --------

    def get_subjects(self) -> List[str]:
        """获取所有科目列表（题目数据）"""
        if self._enable_dynamic:
            dynamic_subjects = self._get_dynamic_subjects()
            if dynamic_subjects:
                return dynamic_subjects
        return list(self._static_subjects)

    def get_knowledge_point_subjects(self) -> List[str]:
        """获取知识点数据中的所有科目列表"""
        return sorted(list(self._static_knowledge_points.keys()))

    def get_questions(self, subject: str = None) -> List[Dict[str, Any]]:
        """
        获取指定科目或所有题目
        :param subject: 科目名字符串，None 表示所有科目
        :return: 题目列表（每道题是 dict，带 subject 字段）
        """
        # 优先使用动态数据源
        if self._enable_dynamic:
            dynamic_questions = self._get_dynamic_questions(subject)
            if dynamic_questions:
                return dynamic_questions

        # 回退到静态数据
        if subject is None:
            all_q = []
            for subj, qs in self._static_questions.items():
                for q in qs:
                    q_copy = dict(q)
                    q_copy["subject"] = subj
                    all_q.append(q_copy)
            return all_q
        if subject not in self._static_questions:
            return []
        result = []
        for q in self._static_questions[subject]:
            q_copy = dict(q)
            q_copy["subject"] = subject
            result.append(q_copy)
        return result

    def get_question_count(self, subject: str = None) -> int:
        """获取题目数量"""
        questions = self.get_questions(subject)
        return len(questions)

    def get_questions_by_chapter(self, subject: str, chapter: str) -> List[Dict[str, Any]]:
        """按章节获取题目"""
        return [q for q in self.get_questions(subject) if q.get("chapter") == chapter]

    def search_questions(self, keyword: str) -> List[Dict[str, Any]]:
        """
        关键词搜索题目（不区分大小写）
        :param keyword: 搜索关键词
        :return: 匹配的题目列表
        """
        if not keyword:
            return []
        keyword = keyword.lower()
        results = []
        for q in self.get_questions():
            question = q.get("question", "") or ""
            explanation = q.get("explanation", "") or ""
            subject = q.get("subject", "") or ""
            chapter = q.get("chapter", "") or ""
            if (keyword in question.lower() or
                keyword in explanation.lower() or
                keyword in subject.lower() or
                keyword in chapter.lower()):
                results.append(q)
        return results

    def get_random_questions(self, subject: str = None, count: int = 10) -> List[Dict[str, Any]]:
        """随机抽取题目"""
        questions = self.get_questions(subject)
        if len(questions) <= count:
            random.shuffle(questions)
            return questions
        return random.sample(questions, count)

    # -------- 知识点相关 --------

    def get_knowledge_points(self, subject: str = None) -> List[Dict[str, Any]]:
        """获取知识点"""
        if subject is None:
            all_kp = []
            for subj, kps in self._static_knowledge_points.items():
                for kp in kps:
                    kp_copy = dict(kp)
                    kp_copy["subject"] = subj
                    all_kp.append(kp_copy)
            return all_kp
        if subject not in self._static_knowledge_points:
            return []
        result = []
        for kp in self._static_knowledge_points[subject]:
            kp_copy = dict(kp)
            kp_copy["subject"] = subject
            result.append(kp_copy)
        return result

    def get_knowledge_point_count(self, subject: str = None) -> int:
        """获取知识点数量"""
        if subject is None:
            return sum(len(kps) for kps in self._static_knowledge_points.values())
        return len(self._static_knowledge_points.get(subject, []))

    def search_knowledge_points(self, keyword: str) -> List[Dict[str, Any]]:
        """关键词搜索知识点"""
        if not keyword:
            return []
        keyword = keyword.lower()
        results = []
        for kp in self.get_knowledge_points():
            if (keyword in kp.get("title", "").lower() or
                keyword in kp.get("content", "").lower() or
                keyword in kp.get("subject", "").lower()):
                results.append(kp)
        return results

    # -------- 背诵卡片相关 --------

    def get_memory_cards(self, category: str = None) -> List[Dict[str, Any]]:
        """获取背诵卡片"""
        if category is None:
            return self._static_memory_cards
        return [c for c in self._static_memory_cards if c.get("category") == category]

    def get_memory_card_count(self, category: str = None) -> int:
        """获取卡片数量"""
        return len(self.get_memory_cards(category))

    def get_memory_card_categories(self) -> List[str]:
        """获取背诵卡片的所有分类"""
        categories = set()
        for card in self._static_memory_cards:
            if card.get("category"):
                categories.add(card["category"])
        return sorted(list(categories))

    def shuffle_memory_cards(self, cards: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """打乱卡片顺序"""
        shuffled = cards[:]
        random.shuffle(shuffled)
        return shuffled

    # -------- 统计信息 --------

    def get_stats(self) -> Dict[str, Any]:
        """获取整体数据统计"""
        stats = {
            "total_questions": self.get_question_count(),
            "total_knowledge_points": self.get_knowledge_point_count(),
            "total_memory_cards": self.get_memory_card_count(),
            "subjects": {},
        }
        for subj in self.get_subjects():
            stats["subjects"][subj] = {
                "questions": self.get_question_count(subj),
                "knowledge_points": self.get_knowledge_point_count(subj),
            }
        return stats

    # -------- 动态数据源管理 --------

    def is_dynamic_enabled(self) -> bool:
        """检查是否启用动态数据源"""
        return self._enable_dynamic

    def refresh_dynamic_sources(self) -> bool:
        """刷新动态数据源"""
        if not self._enable_dynamic:
            return False
        try:
            self._init_dynamic_sources()
            return True
        except Exception:
            return False

    def get_data_source_manager(self) -> Optional[DataSourceManager]:
        """获取数据源管理器"""
        return self._data_source_manager

    def get_cache_manager(self) -> Optional[QuestionCacheManager]:
        """获取缓存管理器"""
        return self._cache_manager

    def get_version_manager(self) -> Optional[VersionManager]:
        """获取版本管理器"""
        return self._version_manager

    def get_config_manager(self) -> Optional[ConfigManager]:
        """获取配置管理器"""
        return self._config_manager

    def check_for_updates(self) -> Dict[str, Any]:
        """检查更新"""
        if not self._enable_dynamic or not self._version_manager:
            return {"available": False}

        try:
            sources = self._data_source_manager.get_all_sources()
            for source in sources:
                update_info = self._version_manager.check_for_update(source)
                if update_info:
                    return {
                        "available": True,
                        "version": update_info.version,
                        "source": source.get_name()
                    }
            return {"available": False}
        except Exception:
            return {"available": False}

    def perform_update(self) -> Dict[str, Any]:
        """执行更新"""
        if not self._enable_dynamic or not self._version_manager or not self._data_source_manager:
            return {"success": False, "error": "动态数据源未启用"}

        try:
            record = self._version_manager.perform_update(self._data_source_manager)
            self._init_dynamic_sources()
            
            if self._cache_manager:
                self._cache_manager.invalidate_all()
            
            return {
                "success": record.status == "success",
                "version": record.version,
                "added": record.added,
                "updated": record.updated,
                "removed": record.removed,
                "error": record.error_message if record.status != "success" else ""
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_version_info(self) -> Dict[str, Any]:
        """获取版本信息"""
        if not self._enable_dynamic or not self._version_manager:
            return {"version": "1.0"}
        
        try:
            version_info = self._version_manager.get_current_version()
            return {
                "version": version_info.version,
                "updated_at": version_info.updated_at,
                "question_count": version_info.question_count
            }
        except Exception:
            return {"version": "1.0"}
