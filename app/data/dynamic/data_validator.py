# -*- coding: utf-8 -*-
"""
数据验证与清理器
=====================
实现数据验证和清理功能，确保题库数据的完整性和一致性
"""

import re
from typing import List, Dict, Any, Tuple, Optional
from .question_model import Question, QuestionOption


class ValidationError:
    """验证错误"""

    def __init__(self, field: str, message: str, severity: str = "error"):
        self.field = field
        self.message = message
        self.severity = severity

    def to_dict(self) -> Dict[str, str]:
        return {
            "field": self.field,
            "message": self.message,
            "severity": self.severity
        }


class DataValidator:
    """数据验证器"""

    VALID_SUBJECTS = [
        "民法", "刑法", "行政法", "商法", "经济法",
        "刑事诉讼法", "民事诉讼法", "理论法", "国际法",
        "知识产权法", "环境资源法", "劳动与社会保障法", "司法制度"
    ]

    VALID_QUESTION_TYPES = ["单选", "多选", "不定项", "判断"]

    MIN_QUESTION_LENGTH = 10
    MAX_QUESTION_LENGTH = 5000
    MAX_OPTION_COUNT = 10
    MIN_OPTION_COUNT = 2

    @staticmethod
    def validate_question(question: Question) -> List[ValidationError]:
        """验证单个题目"""
        errors = []
        
        if question.id <= 0:
            errors.append(ValidationError("id", "题目ID必须大于0"))
        
        if not question.subject or not question.subject.strip():
            errors.append(ValidationError("subject", "科目不能为空"))
        elif question.subject not in DataValidator.VALID_SUBJECTS:
            errors.append(ValidationError("subject", f"科目 '{question.subject}' 不在有效科目列表中"))
        
        if question.type not in DataValidator.VALID_QUESTION_TYPES:
            errors.append(ValidationError("type", f"题型 '{question.type}' 无效，有效题型: {DataValidator.VALID_QUESTION_TYPES}"))
        
        question_text = question.question or ""
        if len(question_text) < DataValidator.MIN_QUESTION_LENGTH:
            errors.append(ValidationError("question", f"题目内容过短，至少需要{DataValidator.MIN_QUESTION_LENGTH}个字符"))
        elif len(question_text) > DataValidator.MAX_QUESTION_LENGTH:
            errors.append(ValidationError("question", f"题目内容过长，最多允许{DataValidator.MAX_QUESTION_LENGTH}个字符"))
        
        if not question.options or len(question.options) < DataValidator.MIN_OPTION_COUNT:
            errors.append(ValidationError("options", f"选项数量不足，至少需要{DataValidator.MIN_OPTION_COUNT}个选项"))
        elif len(question.options) > DataValidator.MAX_OPTION_COUNT:
            errors.append(ValidationError("options", f"选项数量过多，最多允许{DataValidator.MAX_OPTION_COUNT}个选项"))
        
        for idx, opt in enumerate(question.options):
            opt_errors = DataValidator.validate_option(opt, idx)
            errors.extend(opt_errors)
        
        if not question.answer or not question.answer.strip():
            errors.append(ValidationError("answer", "答案不能为空"))
        else:
            valid_labels = [opt.label for opt in question.options]
            if question.answer not in valid_labels:
                errors.append(ValidationError("answer", f"答案 '{question.answer}' 不在选项标签中"))
        
        if not question.explanation or not question.explanation.strip():
            errors.append(ValidationError("explanation", "解析不能为空"))
        elif len(question.explanation) < 10:
            errors.append(ValidationError("explanation", "解析内容过短，至少需要10个字符"))
        
        if question.difficulty < 1 or question.difficulty > 5:
            errors.append(ValidationError("difficulty", "难度值必须在1-5之间"))
        
        return errors

    @staticmethod
    def validate_option(option: QuestionOption, index: int = 0) -> List[ValidationError]:
        """验证单个选项"""
        errors = []
        
        if not option.label or not option.label.strip():
            errors.append(ValidationError(f"options[{index}].label", f"选项{index+1}的标签不能为空"))
        elif not option.label.isalpha():
            errors.append(ValidationError(f"options[{index}].label", f"选项{index+1}的标签必须是字母"))
        
        text = option.text or ""
        if not text.strip():
            errors.append(ValidationError(f"options[{index}].text", f"选项{index+1}的内容不能为空"))
        elif len(text) < 2:
            errors.append(ValidationError(f"options[{index}].text", f"选项{index+1}的内容过短"))
        
        return errors

    @staticmethod
    def validate_questions(questions: List[Question]) -> Dict[int, List[ValidationError]]:
        """验证题目列表"""
        results = {}
        for idx, question in enumerate(questions):
            errors = DataValidator.validate_question(question)
            if errors:
                results[idx] = errors
        return results

    @staticmethod
    def is_valid_question(question: Question) -> bool:
        """检查题目是否有效"""
        return len(DataValidator.validate_question(question)) == 0

    @staticmethod
    def validate_subject(subject: str) -> bool:
        """验证科目名称"""
        return subject in DataValidator.VALID_SUBJECTS

    @staticmethod
    def validate_version(version: str) -> bool:
        """验证版本号格式"""
        pattern = r'^\d+\.\d+(\.\d+)?$'
        return bool(re.match(pattern, version))


class DataCleaner:
    """数据清理器"""

    @staticmethod
    def clean_question(question: Question) -> Question:
        """清理单个题目"""
        question.subject = (question.subject or "").strip()
        question.chapter = (question.chapter or "").strip()
        question.question = DataCleaner._clean_text(question.question or "")
        question.answer = (question.answer or "").strip().upper()
        question.explanation = DataCleaner._clean_text(question.explanation or "")
        question.knowledge_point = (question.knowledge_point or "").strip()
        
        question.options = [DataCleaner.clean_option(opt) for opt in question.options]
        
        return question

    @staticmethod
    def clean_option(option: QuestionOption) -> QuestionOption:
        """清理单个选项"""
        option.label = (option.label or "").strip().upper()
        option.text = DataCleaner._clean_text(option.text or "")
        return option

    @staticmethod
    def _clean_text(text: str) -> str:
        """清理文本内容"""
        if not text:
            return ""
        
        text = text.strip()
        
        text = text.replace('\r\n', '\n')
        text = text.replace('\r', '\n')
        
        text = re.sub(r'\n+', '\n', text)
        text = re.sub(r' +', ' ', text)
        
        return text.strip()

    @staticmethod
    def normalize_answer(answer: str) -> str:
        """标准化答案格式"""
        if not answer:
            return ""
        
        answer = answer.strip().upper()
        
        answer = re.sub(r'[^A-Z]', '', answer)
        
        return answer

    @staticmethod
    def deduplicate_questions(questions: List[Question]) -> Tuple[List[Question], List[int]]:
        """去重题目列表"""
        seen = set()
        unique_questions = []
        duplicate_indices = []
        
        for idx, question in enumerate(questions):
            q_key = (question.id, question.subject)
            if q_key in seen:
                duplicate_indices.append(idx)
            else:
                seen.add(q_key)
                unique_questions.append(question)
        
        return unique_questions, duplicate_indices

    @staticmethod
    def filter_valid_questions(questions: List[Question]) -> Tuple[List[Question], List[int]]:
        """筛选有效的题目"""
        valid_questions = []
        invalid_indices = []
        
        for idx, question in enumerate(questions):
            if DataValidator.is_valid_question(question):
                valid_questions.append(question)
            else:
                invalid_indices.append(idx)
        
        return valid_questions, invalid_indices

    @staticmethod
    def clean_and_validate(questions: List[Question]) -> Dict[str, Any]:
        """清理并验证题目列表"""
        cleaned = [DataCleaner.clean_question(q) for q in questions]
        valid, invalid_indices = DataCleaner.filter_valid_questions(cleaned)
        unique, duplicate_indices = DataCleaner.deduplicate_questions(valid)
        
        validation_errors = DataValidator.validate_questions(cleaned)
        
        return {
            "cleaned": cleaned,
            "valid": unique,
            "invalid_indices": invalid_indices,
            "duplicate_indices": duplicate_indices,
            "validation_errors": validation_errors,
            "original_count": len(questions),
            "cleaned_count": len(cleaned),
            "valid_count": len(unique),
            "invalid_count": len(invalid_indices),
            "duplicate_count": len(duplicate_indices)
        }


__all__ = [
    "ValidationError",
    "DataValidator",
    "DataCleaner"
]
