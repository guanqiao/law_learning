# 数据层 - 法考题库、知识点、背诵卡片

from .questions import QUESTIONS
from .knowledge_points import KNOWLEDGE_POINTS
from .memory_cards import MEMORY_CARDS

# 8大科目
SUBJECTS = [
    "民法",
    "刑法",
    "行政法",
    "民诉法",
    "刑诉法",
    "理论法",
    "三国法",
    "商经法"
]

__all__ = ["QUESTIONS", "KNOWLEDGE_POINTS", "MEMORY_CARDS", "SUBJECTS"]
