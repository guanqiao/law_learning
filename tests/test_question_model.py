import pytest
from app.data.dynamic.question_model import Question, QuestionOption, generate_id, get_current_timestamp


class TestQuestionOption:
    """QuestionOption数据模型测试"""

    def test_create_option(self):
        """测试创建选项"""
        opt = QuestionOption(label="A", text="选项A内容")
        
        assert opt.label == "A"
        assert opt.text == "选项A内容"


class TestQuestion:
    """Question数据模型测试"""

    def test_create_question(self):
        """测试创建题目"""
        options = [
            QuestionOption(label="A", text="选项A"),
            QuestionOption(label="B", text="选项B"),
        ]
        question = Question(
            id=1,
            subject="民法",
            question="这是一道测试题",
            options=options,
            answer="A",
            explanation="解析内容"
        )
        
        assert question.id == 1
        assert question.subject == "民法"
        assert question.question == "这是一道测试题"
        assert len(question.options) == 2
        assert question.answer == "A"
        assert question.explanation == "解析内容"

    def test_to_dict(self):
        """测试转换为字典"""
        options = [
            QuestionOption(label="A", text="选项A"),
            QuestionOption(label="B", text="选项B"),
        ]
        question = Question(
            id=1,
            subject="民法",
            question="测试题",
            options=options,
            answer="A",
            explanation="解析"
        )
        
        result = question.to_dict()
        
        assert result["id"] == 1
        assert result["subject"] == "民法"
        assert result["question"] == "测试题"
        assert len(result["options"]) == 2
        assert result["options"][0]["label"] == "A"
        assert result["answer"] == "A"

    def test_from_dict_with_dict_options(self):
        """测试从字典创建（字典格式选项）"""
        data = {
            "id": 1,
            "subject": "刑法",
            "question": "测试题",
            "options": [
                {"label": "A", "text": "选项A"},
                {"label": "B", "text": "选项B"},
            ],
            "answer": "B",
            "explanation": "解析"
        }
        
        question = Question.from_dict(data)
        
        assert question.id == 1
        assert question.subject == "刑法"
        assert len(question.options) == 2
        assert question.options[0].label == "A"

    def test_from_dict_with_string_options(self):
        """测试从字典创建（字符串格式选项）"""
        data = {
            "id": 2,
            "subject": "民法",
            "question": "测试题",
            "options": ["A. 选项A", "B. 选项B"],
            "answer": "A",
            "explanation": "解析"
        }
        
        question = Question.from_dict(data)
        
        assert len(question.options) == 2
        assert question.options[0].label == "A"
        assert question.options[0].text == "选项A"

    def test_validate_valid(self):
        """测试验证有效题目"""
        options = [
            QuestionOption(label="A", text="选项A"),
            QuestionOption(label="B", text="选项B"),
        ]
        question = Question(
            id=1,
            subject="民法",
            question="这是一道测试题",
            options=options,
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        
        errors = question.validate()
        
        assert len(errors) == 0
        assert question.is_valid() is True

    def test_validate_invalid_id(self):
        """测试验证无效ID"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=0, subject="民法", question="题", options=options, answer="A", explanation="解析")
        
        errors = question.validate()
        
        assert "题目ID必须大于0" in errors

    def test_validate_empty_subject(self):
        """测试验证空科目"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=1, subject="", question="题", options=options, answer="A", explanation="解析")
        
        errors = question.validate()
        
        assert "科目不能为空" in errors

    def test_validate_empty_question(self):
        """测试验证空题目内容"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=1, subject="民法", question="", options=options, answer="A", explanation="解析")
        
        errors = question.validate()
        
        assert "题目内容不能为空" in errors

    def test_validate_few_options(self):
        """测试验证选项不足"""
        options = [QuestionOption(label="A", text="A")]
        question = Question(id=1, subject="民法", question="题", options=options, answer="A", explanation="解析")
        
        errors = question.validate()
        
        assert "选项数量至少为2个" in errors

    def test_validate_empty_answer(self):
        """测试验证空答案"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=1, subject="民法", question="题", options=options, answer="", explanation="解析")
        
        errors = question.validate()
        
        assert "答案不能为空" in errors

    def test_validate_empty_explanation(self):
        """测试验证空解析"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=1, subject="民法", question="题", options=options, answer="A", explanation="")
        
        errors = question.validate()
        
        assert "答案解析不能为空" in errors

    def test_validate_invalid_difficulty(self):
        """测试验证无效难度"""
        options = [QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")]
        question = Question(id=1, subject="民法", question="题", options=options, answer="A", explanation="解析", difficulty=0)
        
        errors = question.validate()
        
        assert "难度级别必须在1-5之间" in errors

    def test_is_valid_false(self):
        """测试无效题目"""
        options = [QuestionOption(label="A", text="A")]
        question = Question(id=1, subject="民法", question="题", options=options, answer="A", explanation="解析")
        
        assert question.is_valid() is False


class TestHelperFunctions:
    """辅助函数测试"""

    def test_generate_id(self):
        """测试生成ID"""
        id1 = generate_id("民法", 1)
        id2 = generate_id("刑法", 1)
        id3 = generate_id("民法", 2)
        
        assert id1 != id2
        assert id1 != id3
        assert id2 != id3
        assert id1 > 0

    def test_generate_id_with_source(self):
        """测试带来源的ID生成"""
        id1 = generate_id("民法", 1, "main")
        id2 = generate_id("民法", 1, "module")
        
        assert id1 != id2

    def test_get_current_timestamp(self):
        """测试获取时间戳"""
        timestamp = get_current_timestamp()
        
        assert isinstance(timestamp, str)
        assert len(timestamp) == 19