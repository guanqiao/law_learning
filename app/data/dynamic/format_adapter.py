# -*- coding: utf-8 -*-
"""
数据格式适配器
=====================
实现数据格式转换，将不同格式转换为标准格式
支持两种现有格式：
1. questions.py 格式（主格式）
2. questions/*.py 格式（分科格式）
"""

from typing import List, Dict, Any
from .question_model import Question, QuestionOption, generate_id, get_current_timestamp


class QuestionFormatAdapter:
    """题目数据格式适配器"""

    @staticmethod
    def convert_main_format(raw_data: Dict[str, Any], source: str = "main") -> List[Question]:
        """
        转换 questions.py 主格式数据为标准格式
        主格式特点：
        - options 是纯文本列表，如 ["A. xxx", "B. xxx"]
        - 答案说明字段为 explanation
        - 包含 chapter 和 difficulty 字段
        """
        questions = []
        for subject, subject_questions in raw_data.items():
            for idx, q_data in enumerate(subject_questions):
                options = []
                for opt in q_data.get("options", []):
                    if isinstance(opt, str) and len(opt) >= 2:
                        label = opt[0]
                        text = opt[2:].strip() if len(opt) > 2 else ""
                        options.append(QuestionOption(label=label, text=text))
                    elif isinstance(opt, dict):
                        options.append(QuestionOption(
                            label=opt.get("label", "").strip(),
                            text=opt.get("text", "").strip()
                        ))

                question_id = q_data.get("id", idx + 1)
                if question_id <= 0:
                    question_id = generate_id(subject, idx + 1, source)

                question = Question(
                    id=question_id,
                    subject=subject,
                    chapter=q_data.get("chapter"),
                    type=q_data.get("type", "单选"),
                    question=q_data.get("question", ""),
                    options=options,
                    answer=q_data.get("answer", ""),
                    explanation=q_data.get("explanation", q_data.get("analysis", "")),
                    difficulty=q_data.get("difficulty", 2),
                    knowledge_point=q_data.get("knowledge_point"),
                    source=source,
                    version=q_data.get("version", "1.0"),
                    updated_at=q_data.get("updated_at", get_current_timestamp())
                )
                questions.append(question)
        return questions

    @staticmethod
    def convert_subject_module_format(raw_data: List[Dict[str, Any]], subject: str, 
                                      source: str = "module") -> List[Question]:
        """
        转换 questions/*.py 分科模块格式为标准格式
        分科格式特点：
        - options 是字典列表，如 [{"label": "A", "text": "xxx"}]
        - 答案说明字段为 analysis
        - 不包含 chapter 和 difficulty 字段
        - 不包含题目ID
        """
        questions = []
        for idx, q_data in enumerate(raw_data):
            options = []
            for opt in q_data.get("options", []):
                if isinstance(opt, dict):
                    options.append(QuestionOption(
                        label=opt.get("label", "").strip(),
                        text=opt.get("text", "").strip()
                    ))
                elif isinstance(opt, str) and len(opt) >= 2:
                    label = opt[0]
                    text = opt[2:].strip() if len(opt) > 2 else ""
                    options.append(QuestionOption(label=label, text=text))

            question_id = q_data.get("id", 0)
            if question_id <= 0:
                question_id = generate_id(subject, idx + 1, source)

            question = Question(
                id=question_id,
                subject=subject,
                chapter=q_data.get("chapter"),
                type=q_data.get("type", "单选"),
                question=q_data.get("question", ""),
                options=options,
                answer=q_data.get("answer", ""),
                explanation=q_data.get("analysis", q_data.get("explanation", "")),
                difficulty=q_data.get("difficulty", 2),
                knowledge_point=q_data.get("knowledge_point"),
                source=source,
                version=q_data.get("version", "1.0"),
                updated_at=q_data.get("updated_at", get_current_timestamp())
            )
            questions.append(question)
        return questions

    @staticmethod
    def convert_json_format(raw_data: List[Dict[str, Any]], source: str = "json") -> List[Question]:
        """
        转换 JSON 格式数据为标准格式
        JSON 格式特点：
        - 标准格式的 JSON 序列化
        """
        questions = []
        for idx, q_data in enumerate(raw_data):
            question = Question.from_dict(q_data)
            question.source = question.source or source
            question.version = question.version or "1.0"
            question.updated_at = question.updated_at or get_current_timestamp()
            
            if question.id <= 0:
                question.id = generate_id(question.subject, idx + 1, source)
                
            questions.append(question)
        return questions

    @staticmethod
    def convert_csv_format(csv_rows: List[Dict[str, Any]], subject: str, 
                           source: str = "csv") -> List[Question]:
        """
        转换 CSV 格式数据为标准格式
        CSV 格式特点：
        - 每行一个题目
        - 选项用分号或竖线分隔
        """
        questions = []
        for idx, row in enumerate(csv_rows):
            options = []
            options_str = row.get("options", "")
            if options_str:
                for opt in options_str.split(";"):
                    opt = opt.strip()
                    if opt:
                        label = opt[0]
                        text = opt[2:] if len(opt) > 2 else ""
                        options.append(QuestionOption(label=label, text=text))

            question_id = int(row.get("id", idx + 1))
            if question_id <= 0:
                question_id = generate_id(subject, idx + 1, source)

            question = Question(
                id=question_id,
                subject=subject,
                chapter=row.get("chapter"),
                type=row.get("type", "单选"),
                question=row.get("question", ""),
                options=options,
                answer=row.get("answer", ""),
                explanation=row.get("explanation", row.get("analysis", "")),
                difficulty=int(row.get("difficulty", 2)),
                knowledge_point=row.get("knowledge_point"),
                source=source,
                version=row.get("version", "1.0"),
                updated_at=row.get("updated_at", get_current_timestamp())
            )
            questions.append(question)
        return questions

    @staticmethod
    def convert_remote_api_format(raw_data: Dict[str, Any], source: str = "api") -> List[Question]:
        """
        转换远程 API 返回格式为标准格式
        API 格式特点：
        - 通常包含 pagination 信息
        - 数据在 data 字段中
        """
        data_list = raw_data.get("data", raw_data.get("questions", []))
        if isinstance(data_list, dict):
            data_list = list(data_list.values())
        
        questions = []
        for idx, q_data in enumerate(data_list):
            question = Question.from_dict(q_data)
            question.source = question.source or source
            question.version = question.version or "1.0"
            question.updated_at = question.updated_at or get_current_timestamp()
            
            if question.id <= 0:
                question.id = generate_id(question.subject, idx + 1, source)
                
            questions.append(question)
        return questions

    @staticmethod
    def convert_auto(raw_data: Any, subject: str = "", source: str = "auto") -> List[Question]:
        """
        自动检测并转换数据格式
        根据数据结构自动选择合适的转换方法
        """
        if isinstance(raw_data, dict):
            if "data" in raw_data or "questions" in raw_data:
                return QuestionFormatAdapter.convert_remote_api_format(raw_data, source)
            if all(isinstance(v, list) for v in raw_data.values()):
                return QuestionFormatAdapter.convert_main_format(raw_data, source)
        
        if isinstance(raw_data, list):
            if raw_data and isinstance(raw_data[0], dict):
                has_label_text = all("label" in opt for q in raw_data for opt in q.get("options", []))
                has_analysis = any("analysis" in q for q in raw_data)
                if has_label_text or has_analysis:
                    return QuestionFormatAdapter.convert_subject_module_format(raw_data, subject, source)
                return QuestionFormatAdapter.convert_json_format(raw_data, source)
        
        raise ValueError(f"无法自动检测数据格式: {type(raw_data)}")

    @staticmethod
    def convert_to_dict(questions: List[Question]) -> List[Dict[str, Any]]:
        """
        将标准格式题目列表转换为字典列表
        """
        return [q.to_dict() for q in questions]
