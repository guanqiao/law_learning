import pytest
from app.data.dynamic.data_validator import ValidationError, DataValidator, DataCleaner
from app.data.dynamic.question_model import Question, QuestionOption


class TestValidationError:
    """测试ValidationError类"""

    def test_to_dict(self):
        """测试转换为字典"""
        error = ValidationError("field", "message", "warning")
        result = error.to_dict()
        assert result["field"] == "field"
        assert result["message"] == "message"
        assert result["severity"] == "warning"


class TestDataValidator:
    """测试DataValidator类"""

    def test_validate_question_valid(self):
        """测试验证有效题目"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="这是一道有效的测试题目，内容足够长以满足最低要求。",
            options=[
                QuestionOption(label="A", text="选项A内容"),
                QuestionOption(label="B", text="选项B内容"),
                QuestionOption(label="C", text="选项C内容"),
                QuestionOption(label="D", text="选项D内容"),
            ],
            answer="A",
            explanation="这是一个详细的解析说明，确保内容长度超过10个字符。",
            difficulty=3,
            chapter="第一章",
            knowledge_point="知识点1"
        )
        errors = DataValidator.validate_question(question)
        assert len(errors) == 0

    def test_validate_question_invalid_id(self):
        """测试验证无效题目ID"""
        question = Question(
            id=0,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "id" for e in errors)

    def test_validate_question_invalid_subject(self):
        """测试验证无效科目"""
        question = Question(
            id=1,
            subject="非法科目",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "subject" for e in errors)

    def test_validate_question_empty_subject(self):
        """测试验证空科目"""
        question = Question(
            id=1,
            subject="",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "subject" for e in errors)

    def test_validate_question_invalid_type(self):
        """测试验证无效题型"""
        question = Question(
            id=1,
            subject="民法",
            type="无效题型",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "type" for e in errors)

    def test_validate_question_too_short(self):
        """测试验证题目内容过短"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="短",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "question" for e in errors)

    def test_validate_question_invalid_options_count(self):
        """测试验证选项数量不足"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "options" for e in errors)

    def test_validate_question_invalid_option(self):
        """测试验证无效选项"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="", text="A"), QuestionOption(label="B", text="")],
            answer="A",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert len(errors) > 0

    def test_validate_question_invalid_answer(self):
        """测试验证无效答案"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="Z",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "answer" for e in errors)

    def test_validate_question_empty_answer(self):
        """测试验证空答案"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="",
            explanation="解析内容",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "answer" for e in errors)

    def test_validate_question_empty_explanation(self):
        """测试验证空解析"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "explanation" for e in errors)

    def test_validate_question_short_explanation(self):
        """测试验证解析过短"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="短",
            difficulty=3
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "explanation" for e in errors)

    def test_validate_question_invalid_difficulty(self):
        """测试验证无效难度值"""
        question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="测试题目内容",
            options=[QuestionOption(label="A", text="A"), QuestionOption(label="B", text="B")],
            answer="A",
            explanation="解析内容",
            difficulty=0
        )
        errors = DataValidator.validate_question(question)
        assert any(e.field == "difficulty" for e in errors)

    def test_validate_option_invalid(self):
        """测试验证无效选项"""
        option = QuestionOption(label="1", text="")
        errors = DataValidator.validate_option(option, 0)
        assert len(errors) > 0

    def test_validate_questions(self):
        """测试验证题目列表"""
        questions = [
            Question(id=1, subject="民法", type="单选", question="短", options=[], answer="", explanation="", difficulty=3),
            Question(id=2, subject="刑法", type="单选", question="有效题目内容足够长以满足验证要求", options=[QuestionOption(label="A", text="选项A内容"), QuestionOption(label="B", text="选项B内容")], answer="A", explanation="这是一个详细的解析说明，确保内容长度超过10个字符。", difficulty=3),
        ]
        results = DataValidator.validate_questions(questions)
        assert 0 in results
        assert 1 not in results

    def test_is_valid_question(self):
        """测试检查题目是否有效"""
        valid_question = Question(
            id=1,
            subject="民法",
            type="单选",
            question="有效题目内容足够长以满足验证要求",
            options=[QuestionOption(label="A", text="选项A内容"), QuestionOption(label="B", text="选项B内容")],
            answer="A",
            explanation="这是一个详细的解析说明，确保内容长度超过10个字符。",
            difficulty=3
        )
        invalid_question = Question(id=0, subject="", type="", question="", options=[], answer="", explanation="", difficulty=0)
        assert DataValidator.is_valid_question(valid_question) is True
        assert DataValidator.is_valid_question(invalid_question) is False

    def test_validate_subject(self):
        """测试验证科目名称"""
        assert DataValidator.validate_subject("民法") is True
        assert DataValidator.validate_subject("非法科目") is False

    def test_validate_version(self):
        """测试验证版本号格式"""
        assert DataValidator.validate_version("1.0") is True
        assert DataValidator.validate_version("1.0.1") is True
        assert DataValidator.validate_version("1") is False
        assert DataValidator.validate_version("v1.0") is False


class TestDataCleaner:
    """测试DataCleaner类"""

    def test_clean_question(self):
        """测试清理题目"""
        question = Question(
            id=1,
            subject=" 民法 ",
            type="单选",
            question="  测试 题目 内容  ",
            options=[QuestionOption(label="a", text=" 选项A  ")],
            answer=" a ",
            explanation="  解析 内容  ",
            difficulty=3
        )
        cleaned = DataCleaner.clean_question(question)
        assert cleaned.subject == "民法"
        assert cleaned.question == "测试 题目 内容"
        assert cleaned.options[0].label == "A"
        assert cleaned.options[0].text == "选项A"
        assert cleaned.answer == "A"
        assert cleaned.explanation == "解析 内容"

    def test_clean_option(self):
        """测试清理选项"""
        option = QuestionOption(label=" b ", text="  选项B内容  ")
        cleaned = DataCleaner.clean_option(option)
        assert cleaned.label == "B"
        assert cleaned.text == "选项B内容"

    def test_clean_text(self):
        """测试清理文本"""
        text = "  这是\n\n测试\n文本  "
        cleaned = DataCleaner._clean_text(text)
        assert cleaned == "这是\n测试\n文本"

    def test_normalize_answer(self):
        """测试标准化答案"""
        assert DataCleaner.normalize_answer("a") == "A"
        assert DataCleaner.normalize_answer("A,B") == "AB"
        assert DataCleaner.normalize_answer("a b c") == "ABC"
        assert DataCleaner.normalize_answer("") == ""

    def test_deduplicate_questions(self):
        """测试去重题目"""
        q1 = Question(id=1, subject="民法", type="单选", question="q1", options=[], answer="", explanation="", difficulty=1)
        q2 = Question(id=1, subject="民法", type="单选", question="q1", options=[], answer="", explanation="", difficulty=1)
        q3 = Question(id=2, subject="民法", type="单选", question="q2", options=[], answer="", explanation="", difficulty=1)
        questions = [q1, q2, q3]
        unique, duplicates = DataCleaner.deduplicate_questions(questions)
        assert len(unique) == 2
        assert duplicates == [1]

    def test_filter_valid_questions(self):
        """测试筛选有效题目"""
        valid_q = Question(id=1, subject="民法", type="单选", question="有效题目内容足够长以满足验证要求", options=[QuestionOption(label="A", text="选项A内容"), QuestionOption(label="B", text="选项B内容")], answer="A", explanation="这是一个详细的解析说明，确保内容长度超过10个字符。", difficulty=3)
        invalid_q = Question(id=0, subject="", type="", question="", options=[], answer="", explanation="", difficulty=0)
        questions = [valid_q, invalid_q]
        valid, invalid = DataCleaner.filter_valid_questions(questions)
        assert len(valid) == 1
        assert invalid == [1]

    def test_clean_and_validate(self):
        """测试清理并验证题目列表"""
        q1 = Question(id=1, subject="民法", type="单选", question="有效题目内容足够长以满足验证要求", options=[QuestionOption(label="A", text="选项A内容"), QuestionOption(label="B", text="选项B内容")], answer="A", explanation="这是一个详细的解析说明，确保内容长度超过10个字符。", difficulty=3)
        q2 = Question(id=1, subject="民法", type="单选", question="有效题目内容足够长以满足验证要求", options=[QuestionOption(label="A", text="选项A内容"), QuestionOption(label="B", text="选项B内容")], answer="A", explanation="这是一个详细的解析说明，确保内容长度超过10个字符。", difficulty=3)
        q3 = Question(id=2, subject="", type="", question="", options=[], answer="", explanation="", difficulty=0)
        questions = [q1, q2, q3]
        result = DataCleaner.clean_and_validate(questions)
        assert result["valid_count"] == 1
        assert result["duplicate_count"] == 1
        assert result["invalid_count"] == 1
