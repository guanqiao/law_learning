# -*- coding: utf-8 -*-
"""
测试标准题目数据模型和格式适配器
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from app.data.dynamic.question_model import Question, QuestionOption, generate_id
from app.data.dynamic.format_adapter import QuestionFormatAdapter
from app.data import QUESTIONS


class TestQuestionModel(unittest.TestCase):
    """测试标准题目数据模型"""

    def test_question_creation(self):
        """测试题目对象创建"""
        options = [
            QuestionOption(label="A", text="选项A"),
            QuestionOption(label="B", text="选项B")
        ]
        q = Question(
            id=1,
            subject="民法",
            chapter="民法总则",
            type="单选",
            question="测试题目",
            options=options,
            answer="A",
            explanation="答案解析",
            difficulty=2,
            knowledge_point="测试知识点"
        )
        self.assertEqual(q.id, 1)
        self.assertEqual(q.subject, "民法")
        self.assertEqual(q.chapter, "民法总则")
        self.assertEqual(q.type, "单选")
        self.assertEqual(q.question, "测试题目")
        self.assertEqual(len(q.options), 2)
        self.assertEqual(q.options[0].label, "A")
        self.assertEqual(q.options[0].text, "选项A")
        self.assertEqual(q.answer, "A")
        self.assertEqual(q.explanation, "答案解析")
        self.assertEqual(q.difficulty, 2)
        self.assertEqual(q.knowledge_point, "测试知识点")

    def test_question_to_dict(self):
        """测试题目对象转换为字典"""
        options = [QuestionOption(label="A", text="选项A")]
        q = Question(id=1, subject="民法", question="测试题", options=options, answer="A", explanation="解析")
        q_dict = q.to_dict()
        self.assertEqual(q_dict["id"], 1)
        self.assertEqual(q_dict["subject"], "民法")
        self.assertEqual(q_dict["question"], "测试题")
        self.assertEqual(len(q_dict["options"]), 1)
        self.assertEqual(q_dict["options"][0]["label"], "A")
        self.assertEqual(q_dict["options"][0]["text"], "选项A")
        self.assertEqual(q_dict["answer"], "A")
        self.assertEqual(q_dict["explanation"], "解析")

    def test_question_from_dict(self):
        """测试从字典创建题目对象"""
        data = {
            "id": 1,
            "subject": "刑法",
            "chapter": "刑法总则",
            "type": "多选",
            "question": "测试题目",
            "options": [
                {"label": "A", "text": "选项A"},
                {"label": "B", "text": "选项B"}
            ],
            "answer": "AB",
            "explanation": "答案解析",
            "difficulty": 3,
            "knowledge_point": "测试知识点"
        }
        q = Question.from_dict(data)
        self.assertEqual(q.id, 1)
        self.assertEqual(q.subject, "刑法")
        self.assertEqual(q.chapter, "刑法总则")
        self.assertEqual(q.type, "多选")
        self.assertEqual(q.question, "测试题目")
        self.assertEqual(len(q.options), 2)
        self.assertEqual(q.options[0].label, "A")
        self.assertEqual(q.options[0].text, "选项A")
        self.assertEqual(q.answer, "AB")
        self.assertEqual(q.explanation, "答案解析")
        self.assertEqual(q.difficulty, 3)
        self.assertEqual(q.knowledge_point, "测试知识点")

    def test_question_validation(self):
        """测试题目数据验证"""
        options = [QuestionOption(label="A", text="选项A"), QuestionOption(label="B", text="选项B")]
        q = Question(id=1, subject="民法", question="测试题", options=options, answer="A", explanation="解析")
        self.assertTrue(q.is_valid())
        self.assertEqual(q.validate(), [])

    def test_question_validation_errors(self):
        """测试题目数据验证错误"""
        q = Question(id=0, subject="", question="", options=[], answer="", explanation="")
        errors = q.validate()
        self.assertIn("题目ID必须大于0", errors)
        self.assertIn("科目不能为空", errors)
        self.assertIn("题目内容不能为空", errors)
        self.assertIn("选项数量至少为2个", errors)
        self.assertIn("答案不能为空", errors)
        self.assertIn("答案解析不能为空", errors)

    def test_generate_id(self):
        """测试ID生成"""
        id1 = generate_id("民法", 1)
        id2 = generate_id("民法", 2)
        id3 = generate_id("刑法", 1)
        self.assertNotEqual(id1, id2)
        self.assertNotEqual(id1, id3)
        self.assertGreater(id1, 0)


class TestFormatAdapter(unittest.TestCase):
    """测试数据格式适配器"""

    def test_convert_main_format(self):
        """测试转换主格式（questions.py）"""
        sample_data = {
            "民法": [
                {
                    "id": 1,
                    "chapter": "民法总则",
                    "type": "单选",
                    "question": "测试题目",
                    "options": ["A. 选项A", "B. 选项B"],
                    "answer": "A",
                    "explanation": "答案解析",
                    "difficulty": 2,
                    "knowledge_point": "测试知识点"
                }
            ]
        }
        questions = QuestionFormatAdapter.convert_main_format(sample_data, "test_main")
        self.assertEqual(len(questions), 1)
        q = questions[0]
        self.assertEqual(q.id, 1)
        self.assertEqual(q.subject, "民法")
        self.assertEqual(q.chapter, "民法总则")
        self.assertEqual(q.type, "单选")
        self.assertEqual(q.question, "测试题目")
        self.assertEqual(len(q.options), 2)
        self.assertEqual(q.options[0].label, "A")
        self.assertEqual(q.options[0].text, "选项A")
        self.assertEqual(q.answer, "A")
        self.assertEqual(q.explanation, "答案解析")
        self.assertEqual(q.difficulty, 2)
        self.assertEqual(q.knowledge_point, "测试知识点")
        self.assertEqual(q.source, "test_main")
        self.assertTrue(q.is_valid())

    def test_convert_subject_module_format(self):
        """测试转换分科模块格式（questions/*.py）"""
        sample_data = [
            {
                "question": "测试题目",
                "options": [
                    {"label": "A", "text": "选项A"},
                    {"label": "B", "text": "选项B"}
                ],
                "answer": "A",
                "analysis": "答案解析",
                "knowledge_point": "测试知识点"
            }
        ]
        questions = QuestionFormatAdapter.convert_subject_module_format(sample_data, "民法", "test_module")
        self.assertEqual(len(questions), 1)
        q = questions[0]
        self.assertEqual(q.subject, "民法")
        self.assertEqual(q.question, "测试题目")
        self.assertEqual(len(q.options), 2)
        self.assertEqual(q.options[0].label, "A")
        self.assertEqual(q.options[0].text, "选项A")
        self.assertEqual(q.answer, "A")
        self.assertEqual(q.explanation, "答案解析")
        self.assertEqual(q.knowledge_point, "测试知识点")
        self.assertEqual(q.source, "test_module")
        self.assertTrue(q.is_valid())

    def test_convert_json_format(self):
        """测试转换JSON格式"""
        sample_data = [
            {
                "id": 1,
                "subject": "民法",
                "question": "测试题目",
                "options": [{"label": "A", "text": "选项A"}, {"label": "B", "text": "选项B"}],
                "answer": "A",
                "explanation": "答案解析"
            }
        ]
        questions = QuestionFormatAdapter.convert_json_format(sample_data, "test_json")
        self.assertEqual(len(questions), 1)
        q = questions[0]
        self.assertEqual(q.id, 1)
        self.assertEqual(q.subject, "民法")
        self.assertEqual(q.source, "test_json")
        self.assertTrue(q.is_valid())

    def test_convert_auto_main_format(self):
        """测试自动检测主格式"""
        sample_data = {
            "民法": [{"question": "test", "options": ["A. opt"], "answer": "A", "explanation": "exp"}],
            "刑法": [{"question": "test2", "options": ["A. opt"], "answer": "A", "explanation": "exp"}]
        }
        questions = QuestionFormatAdapter.convert_auto(sample_data, source="auto_main")
        self.assertEqual(len(questions), 2)
        self.assertEqual(questions[0].subject, "民法")
        self.assertEqual(questions[1].subject, "刑法")

    def test_convert_auto_module_format(self):
        """测试自动检测模块格式"""
        sample_data = [
            {"question": "test", "options": [{"label": "A", "text": "opt"}], "answer": "A", "analysis": "exp"}
        ]
        questions = QuestionFormatAdapter.convert_auto(sample_data, subject="民法", source="auto_module")
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0].subject, "民法")
        self.assertEqual(questions[0].explanation, "exp")

    def test_convert_existing_questions(self):
        """测试转换现有 questions.py 数据"""
        questions = QuestionFormatAdapter.convert_main_format(QUESTIONS, "main")
        self.assertGreater(len(questions), 0)
        for q in questions:
            self.assertTrue(q.is_valid())
            self.assertGreater(q.id, 0)
            self.assertTrue(q.subject)
            self.assertTrue(q.question)
            self.assertTrue(q.answer)
            self.assertTrue(q.explanation)
            self.assertEqual(len(q.options), 4)


if __name__ == "__main__":
    unittest.main()
