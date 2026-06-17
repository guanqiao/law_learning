import pytest
from app.data.dynamic.format_adapter import QuestionFormatAdapter
from app.data.dynamic.question_model import Question, QuestionOption


class TestQuestionFormatAdapter:
    """QuestionFormatAdapter格式适配器测试"""

    def test_convert_main_format(self):
        """测试转换主格式"""
        raw_data = {
            "民法": [
                {
                    "id": 1,
                    "chapter": "第一章",
                    "type": "单选",
                    "question": "测试题1",
                    "options": ["A. 选项A", "B. 选项B"],
                    "answer": "A",
                    "explanation": "解析1",
                    "difficulty": 2
                }
            ],
            "刑法": [
                {
                    "id": 2,
                    "question": "测试题2",
                    "options": ["A. 选项A", "B. 选项B"],
                    "answer": "B",
                    "explanation": "解析2"
                }
            ]
        }
        
        questions = QuestionFormatAdapter.convert_main_format(raw_data, "main")
        
        assert len(questions) == 2
        assert questions[0].subject == "民法"
        assert questions[0].id == 1
        assert questions[1].subject == "刑法"
        assert questions[1].id == 2

    def test_convert_main_format_with_dict_options(self):
        """测试转换主格式（字典选项）"""
        raw_data = {
            "民法": [
                {
                    "id": 1,
                    "question": "测试题",
                    "options": [
                        {"label": "A", "text": "选项A"},
                        {"label": "B", "text": "选项B"},
                    ],
                    "answer": "A",
                    "explanation": "解析"
                }
            ]
        }
        
        questions = QuestionFormatAdapter.convert_main_format(raw_data)
        
        assert len(questions) == 1
        assert len(questions[0].options) == 2
        assert questions[0].options[0].label == "A"

    def test_convert_main_format_auto_generate_id(self):
        """测试主格式自动生成ID"""
        raw_data = {
            "民法": [
                {
                    "id": -1,
                    "question": "测试题",
                    "options": ["A. A", "B. B"],
                    "answer": "A",
                    "explanation": "解析"
                }
            ]
        }
        
        questions = QuestionFormatAdapter.convert_main_format(raw_data)
        
        assert questions[0].id > 0

    def test_convert_subject_module_format(self):
        """测试转换分科模块格式"""
        raw_data = [
            {
                "question": "测试题",
                "options": [
                    {"label": "A", "text": "选项A"},
                    {"label": "B", "text": "选项B"},
                ],
                "answer": "A",
                "analysis": "解析"
            }
        ]
        
        questions = QuestionFormatAdapter.convert_subject_module_format(raw_data, "民法", "module")
        
        assert len(questions) == 1
        assert questions[0].subject == "民法"
        assert questions[0].explanation == "解析"
        assert questions[0].source == "module"

    def test_convert_subject_module_format_with_string_options(self):
        """测试转换分科模块格式（字符串选项）"""
        raw_data = [
            {
                "question": "测试题",
                "options": ["A. 选项A", "B. 选项B"],
                "answer": "A",
                "analysis": "解析"
            }
        ]
        
        questions = QuestionFormatAdapter.convert_subject_module_format(raw_data, "刑法")
        
        assert len(questions[0].options) == 2
        assert questions[0].options[0].text == "选项A"

    def test_convert_json_format(self):
        """测试转换JSON格式"""
        raw_data = [
            {
                "id": 1,
                "subject": "民法",
                "question": "测试题",
                "options": [
                    {"label": "A", "text": "选项A"},
                    {"label": "B", "text": "选项B"},
                ],
                "answer": "A",
                "explanation": "解析"
            }
        ]
        
        questions = QuestionFormatAdapter.convert_json_format(raw_data)
        
        assert len(questions) == 1
        assert questions[0].id == 1
        assert questions[0].subject == "民法"

    def test_convert_csv_format(self):
        """测试转换CSV格式"""
        csv_rows = [
            {
                "id": "1",
                "subject": "民法",
                "question": "测试题",
                "options": "A. 选项A;B. 选项B",
                "answer": "A",
                "explanation": "解析",
                "difficulty": "3"
            }
        ]
        
        questions = QuestionFormatAdapter.convert_csv_format(csv_rows, "民法")
        
        assert len(questions) == 1
        assert questions[0].id == 1
        assert len(questions[0].options) == 2
        assert questions[0].difficulty == 3

    def test_convert_remote_api_format(self):
        """测试转换远程API格式"""
        raw_data = {
            "data": [
                {
                    "id": 1,
                    "subject": "民法",
                    "question": "测试题",
                    "options": [{"label": "A", "text": "A"}, {"label": "B", "text": "B"}],
                    "answer": "A",
                    "explanation": "解析"
                }
            ],
            "total": 1,
            "page": 1
        }
        
        questions = QuestionFormatAdapter.convert_remote_api_format(raw_data)
        
        assert len(questions) == 1
        assert questions[0].subject == "民法"

    def test_convert_remote_api_format_with_questions_key(self):
        """测试转换远程API格式（questions键）"""
        raw_data = {
            "questions": [
                {"id": 1, "subject": "刑法", "question": "题", "options": [], "answer": "A", "explanation": "解析"}
            ]
        }
        
        questions = QuestionFormatAdapter.convert_remote_api_format(raw_data)
        
        assert len(questions) == 1
        assert questions[0].subject == "刑法"

    def test_convert_auto_main_format(self):
        """测试自动检测主格式"""
        raw_data = {
            "民法": [{"question": "题", "options": ["A.A"], "answer": "A", "explanation": "解析"}],
            "刑法": [{"question": "题", "options": ["A.A"], "answer": "A", "explanation": "解析"}]
        }
        
        questions = QuestionFormatAdapter.convert_auto(raw_data)
        
        assert len(questions) == 2

    def test_convert_auto_api_format(self):
        """测试自动检测API格式"""
        raw_data = {
            "data": [{"id": 1, "subject": "民法", "question": "题", "options": [], "answer": "A", "explanation": "解析"}]
        }
        
        questions = QuestionFormatAdapter.convert_auto(raw_data)
        
        assert len(questions) == 1

    def test_convert_auto_subject_module_format(self):
        """测试自动检测分科模块格式"""
        raw_data = [
            {"question": "题", "options": [{"label": "A", "text": "A"}], "answer": "A", "analysis": "解析"}
        ]
        
        questions = QuestionFormatAdapter.convert_auto(raw_data, subject="民法")
        
        assert len(questions) == 1
        assert questions[0].subject == "民法"

    def test_convert_auto_json_format(self):
        """测试自动检测JSON格式"""
        raw_data = [
            {"id": 1, "subject": "民法", "question": "题", "options": [], "answer": "A", "explanation": "解析"}
        ]
        
        questions = QuestionFormatAdapter.convert_auto(raw_data)
        
        assert len(questions) == 1

    def test_convert_auto_invalid_format(self):
        """测试自动检测无效格式"""
        with pytest.raises(ValueError):
            QuestionFormatAdapter.convert_auto("invalid")

    def test_convert_to_dict(self):
        """测试转换为字典列表"""
        questions = [
            Question(
                id=1,
                subject="民法",
                question="测试题",
                options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
                answer="A",
                explanation="解析"
            )
        ]
        
        result = QuestionFormatAdapter.convert_to_dict(questions)
        
        assert len(result) == 1
        assert result[0]["id"] == 1
        assert result[0]["subject"] == "民法"