# -*- coding: utf-8 -*-
from .questions import all_questions as QUESTIONS, get_subjects
from .knowledge_points import KNOWLEDGE_POINTS
from .memory_cards import MEMORY_CARDS

SUBJECTS = [
    "民法",
    "刑法",
    "行政法",
    "商法",
    "经济法",
    "刑事诉讼法",
    "民事诉讼法",
    "理论法",
    "国际法",
    "知识产权法",
    "环境资源法",
    "劳动与社会保障法",
    "司法制度"
]

__all__ = ["QUESTIONS", "KNOWLEDGE_POINTS", "MEMORY_CARDS", "SUBJECTS"]
