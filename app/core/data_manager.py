# 数据管理 - 统一数据访问层
"""
DataManager: 提供标准化的数据查询接口
- 从 app/data 模块加载内置题库、知识点、背诵卡片
- 提供按科目筛选、关键词搜索等查询方法
- 不负责用户数据的持久化（由 ProgressManager 处理）
"""

import random
from app.data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS, SUBJECTS


class DataManager:
    """统一数据访问管理器"""

    def __init__(self):
        self.questions = QUESTIONS
        self.knowledge_points = KNOWLEDGE_POINTS
        self.memory_cards = MEMORY_CARDS
        self.subjects = SUBJECTS

    # -------- 题库相关 --------

    def get_subjects(self):
        """获取所有科目列表"""
        return list(self.subjects)

    def get_questions(self, subject=None):
        """
        获取指定科目或所有题目
        :param subject: 科目名字符串，None 表示所有科目
        :return: 题目列表（每道题是 dict，带 subject 字段）
        """
        if subject is None:
            all_q = []
            for subj, qs in self.questions.items():
                for q in qs:
                    q_copy = dict(q)
                    q_copy["subject"] = subj
                    all_q.append(q_copy)
            return all_q
        if subject not in self.questions:
            return []
        result = []
        for q in self.questions[subject]:
            q_copy = dict(q)
            q_copy["subject"] = subject
            result.append(q_copy)
        return result

    def get_question_count(self, subject=None):
        """获取题目数量"""
        if subject is None:
            return sum(len(qs) for qs in self.questions.values())
        return len(self.questions.get(subject, []))

    def get_questions_by_chapter(self, subject, chapter):
        """按章节获取题目"""
        return [q for q in self.get_questions(subject) if q.get("chapter") == chapter]

    def search_questions(self, keyword):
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
            if (keyword in q.get("question", "").lower() or
                keyword in q.get("explanation", "").lower() or
                keyword in q.get("subject", "").lower() or
                keyword in q.get("chapter", "").lower()):
                results.append(q)
        return results

    def get_random_questions(self, subject=None, count=10):
        """随机抽取题目"""
        questions = self.get_questions(subject)
        if len(questions) <= count:
            random.shuffle(questions)
            return questions
        return random.sample(questions, count)

    # -------- 知识点相关 --------

    def get_knowledge_points(self, subject=None):
        """获取知识点"""
        if subject is None:
            all_kp = []
            for subj, kps in self.knowledge_points.items():
                for kp in kps:
                    kp_copy = dict(kp)
                    kp_copy["subject"] = subj
                    all_kp.append(kp_copy)
            return all_kp
        if subject not in self.knowledge_points:
            return []
        result = []
        for kp in self.knowledge_points[subject]:
            kp_copy = dict(kp)
            kp_copy["subject"] = subject
            result.append(kp_copy)
        return result

    def get_knowledge_point_count(self, subject=None):
        """获取知识点数量"""
        if subject is None:
            return sum(len(kps) for kps in self.knowledge_points.values())
        return len(self.knowledge_points.get(subject, []))

    def search_knowledge_points(self, keyword):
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

    def get_memory_cards(self, category=None):
        """获取背诵卡片"""
        if category is None:
            return self.memory_cards
        return [c for c in self.memory_cards if c.get("category") == category]

    def get_memory_card_count(self, category=None):
        """获取卡片数量"""
        return len(self.get_memory_cards(category))

    def get_memory_card_categories(self):
        """获取背诵卡片的所有分类"""
        categories = set()
        for card in self.memory_cards:
            if card.get("category"):
                categories.add(card["category"])
        return sorted(list(categories))

    def shuffle_memory_cards(self, cards):
        """打乱卡片顺序"""
        shuffled = cards[:]
        random.shuffle(shuffled)
        return shuffled

    # -------- 统计信息 --------

    def get_stats(self):
        """获取整体数据统计"""
        stats = {
            "total_questions": self.get_question_count(),
            "total_knowledge_points": self.get_knowledge_point_count(),
            "total_memory_cards": self.get_memory_card_count(),
            "subjects": {},
        }
        for subj in self.subjects:
            stats["subjects"][subj] = {
                "questions": self.get_question_count(subj),
                "knowledge_points": self.get_knowledge_point_count(subj),
            }
        return stats
