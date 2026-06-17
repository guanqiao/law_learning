# -*- coding: utf-8 -*-
"""
标准题目数据模型
=====================
定义统一的题目数据格式，包含字段验证和类型转换
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class QuestionOption:
    """题目选项"""
    label: str
    text: str

    def to_dict(self) -> Dict[str, str]:
        """转换为字典"""
        return {"label": self.label, "text": self.text}

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'QuestionOption':
        """从字典创建选项对象"""
        return cls(label=data.get("label", ""), text=data.get("text", ""))


@dataclass
class Question:
    """标准题目数据模型"""
    id: int
    subject: str
    chapter: Optional[str] = None
    type: str = "单选"
    question: str = ""
    options: List[QuestionOption] = field(default_factory=list)
    answer: str = ""
    explanation: str = ""
    difficulty: int = 2
    knowledge_point: Optional[str] = None
    source: Optional[str] = None
    version: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "subject": self.subject,
            "chapter": self.chapter,
            "type": self.type,
            "question": self.question,
            "options": [{"label": opt.label, "text": opt.text} for opt in self.options],
            "answer": self.answer,
            "explanation": self.explanation,
            "difficulty": self.difficulty,
            "knowledge_point": self.knowledge_point,
            "source": self.source,
            "version": self.version,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Question':
        """从字典创建题目对象"""
        options_data = data.get("options", [])
        options = []
        for opt in options_data:
            if isinstance(opt, dict):
                options.append(QuestionOption(
                    label=opt.get("label", ""),
                    text=opt.get("text", "")
                ))
            elif isinstance(opt, str):
                label = opt[0] if opt else ""
                text = (opt[2:] if len(opt) > 2 else opt[1:] if len(opt) > 1 else "").strip()
                options.append(QuestionOption(label=label, text=text))

        return cls(
            id=data.get("id", 0),
            subject=data.get("subject", ""),
            chapter=data.get("chapter"),
            type=data.get("type", "单选"),
            question=data.get("question", ""),
            options=options,
            answer=data.get("answer", ""),
            explanation=data.get("explanation", ""),
            difficulty=data.get("difficulty", 2),
            knowledge_point=data.get("knowledge_point"),
            source=data.get("source"),
            version=data.get("version"),
            updated_at=data.get("updated_at")
        )

    def validate(self) -> List[str]:
        """验证题目数据完整性"""
        errors = []
        if self.id <= 0:
            errors.append("题目ID必须大于0")
        if not self.subject.strip():
            errors.append("科目不能为空")
        if not self.question.strip():
            errors.append("题目内容不能为空")
        if len(self.options) < 2:
            errors.append("选项数量至少为2个")
        if not self.answer.strip():
            errors.append("答案不能为空")
        if not self.explanation.strip():
            errors.append("答案解析不能为空")
        if self.difficulty < 1 or self.difficulty > 5:
            errors.append("难度级别必须在1-5之间")
        return errors

    def is_valid(self) -> bool:
        """检查题目数据是否有效"""
        return len(self.validate()) == 0


def generate_id(subject: str, base_id: int, source: str = "") -> int:
    """生成题目唯一ID"""
    subject_hash = hash(subject) % 1000
    source_hash = hash(source) % 100 if source else 0
    return (subject_hash * 100000) + (source_hash * 1000) + base_id


def get_current_timestamp() -> str:
    """获取当前时间戳字符串"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
