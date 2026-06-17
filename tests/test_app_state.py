import pytest
from app.core.app_state import AppState


class TestAppState:
    """AppState应用状态管理器测试"""

    def setup_method(self):
        """设置测试环境"""
        self.state = AppState()

    def test_initial_state(self):
        """测试初始状态"""
        assert self.state.current_page is None
        assert self.state.current_subject is None
        assert self.state.current_question_index == 0
        assert self.state.current_kp_index == 0
        assert self.state.current_memory_index == 0
        assert self.state.current_knowledge_point is None
        assert self.state.memory_show_back is False
        assert self.state.exam_mode is False
        assert self.state.wrong_mode is False
        assert self.state.search_keyword == ""

    def test_add_listener(self):
        """测试添加监听者"""
        callback = lambda field, value: None
        self.state.add_listener(callback)
        
        assert callback in self.state._listeners

    def test_add_listener_duplicate(self):
        """测试添加重复监听者"""
        callback = lambda field, value: None
        self.state.add_listener(callback)
        self.state.add_listener(callback)
        
        assert len(self.state._listeners) == 1

    def test_remove_listener(self):
        """测试移除监听者"""
        callback = lambda field, value: None
        self.state.add_listener(callback)
        self.state.remove_listener(callback)
        
        assert callback not in self.state._listeners

    def test_remove_listener_not_found(self):
        """测试移除不存在的监听者"""
        callback = lambda field, value: None
        self.state.remove_listener(callback)
        
        assert len(self.state._listeners) == 0

    def test_set_page(self):
        """测试设置页面"""
        notified_field = []
        notified_value = []
        
        def callback(field, value):
            notified_field.append(field)
            notified_value.append(value)
        
        self.state.add_listener(callback)
        self.state.set_page("practice")
        
        assert self.state.current_page == "practice"
        assert notified_field == ["current_page"]
        assert notified_value == ["practice"]

    def test_set_subject(self):
        """测试设置科目"""
        self.state.set_subject("民法")
        
        assert self.state.current_subject == "民法"
        assert self.state.current_question_index == 0
        assert self.state.current_kp_index == 0

    def test_set_question_index(self):
        """测试设置题目索引"""
        self.state.set_question_index(5)
        
        assert self.state.current_question_index == 5

    def test_next_question(self):
        """测试下一题"""
        self.state.set_question_index(2)
        self.state.next_question()
        
        assert self.state.current_question_index == 3

    def test_prev_question(self):
        """测试上一题"""
        self.state.set_question_index(3)
        self.state.prev_question()
        
        assert self.state.current_question_index == 2

    def test_prev_question_at_zero(self):
        """测试上一题（索引为0）"""
        self.state.set_question_index(0)
        self.state.prev_question()
        
        assert self.state.current_question_index == 0

    def test_set_kp_index(self):
        """测试设置知识点索引"""
        self.state.set_kp_index(5)
        
        assert self.state.current_kp_index == 5

    def test_set_current_knowledge_point(self):
        """测试设置当前知识点名称"""
        self.state.set_current_knowledge_point("物权")
        
        assert self.state.current_knowledge_point == "物权"

    def test_set_memory_index(self):
        """测试设置背诵卡片索引"""
        self.state.memory_show_back = True
        self.state.set_memory_index(3)
        
        assert self.state.current_memory_index == 3
        assert self.state.memory_show_back is False

    def test_toggle_memory_back(self):
        """测试切换背诵卡片正反面"""
        self.state.memory_show_back = False
        self.state.toggle_memory_back()
        
        assert self.state.memory_show_back is True
        
        self.state.toggle_memory_back()
        
        assert self.state.memory_show_back is False

    def test_next_memory_card(self):
        """测试下一张背诵卡片"""
        self.state.current_memory_index = 2
        self.state.memory_show_back = True
        self.state.next_memory_card()
        
        assert self.state.current_memory_index == 3
        assert self.state.memory_show_back is False

    def test_prev_memory_card(self):
        """测试上一张背诵卡片"""
        self.state.current_memory_index = 3
        self.state.memory_show_back = True
        self.state.prev_memory_card()
        
        assert self.state.current_memory_index == 2
        assert self.state.memory_show_back is False

    def test_prev_memory_card_at_zero(self):
        """测试上一张背诵卡片（索引为0）"""
        self.state.current_memory_index = 0
        self.state.memory_show_back = True
        self.state.prev_memory_card()
        
        assert self.state.current_memory_index == 0
        assert self.state.memory_show_back is True

    def test_start_exam(self):
        """测试开始模拟考试"""
        settings = {"subject": "民法", "count": 20, "time_limit": 300}
        questions = [{"id": 1}, {"id": 2}]
        
        self.state.start_exam(settings, questions)
        
        assert self.state.exam_mode is True
        assert self.state.exam_settings == settings
        assert self.state.exam_questions == questions
        assert self.state.exam_answers == {}
        assert self.state.exam_time_remaining == 300
        assert self.state.exam_finished is False

    def test_submit_exam_answer(self):
        """测试提交考试答案"""
        self.state.exam_mode = True
        self.state.exam_answers = {}
        
        self.state.submit_exam_answer(0, "A")
        self.state.submit_exam_answer(1, "B")
        
        assert self.state.exam_answers[0] == "A"
        assert self.state.exam_answers[1] == "B"

    def test_finish_exam(self):
        """测试结束考试"""
        self.state.exam_mode = True
        self.state.exam_finished = False
        
        self.state.finish_exam()
        
        assert self.state.exam_finished is True

    def test_reset_exam(self):
        """测试重置考试状态"""
        self.state.exam_mode = True
        self.state.exam_settings = {"subject": "民法"}
        self.state.exam_questions = [{"id": 1}]
        self.state.exam_answers = {0: "A"}
        self.state.exam_finished = True
        
        self.state.reset_exam()
        
        assert self.state.exam_mode is False
        assert self.state.exam_settings is None
        assert self.state.exam_questions == []
        assert self.state.exam_answers == {}
        assert self.state.exam_finished is False

    def test_set_search_keyword(self):
        """测试设置搜索关键词"""
        self.state.set_search_keyword("物权")
        
        assert self.state.search_keyword == "物权"

    def test_set_search_keyword_empty(self):
        """测试设置空搜索关键词"""
        self.state.set_search_keyword("")
        
        assert self.state.search_keyword == ""

    def test_set_search_keyword_none(self):
        """测试设置None搜索关键词"""
        self.state.set_search_keyword(None)
        
        assert self.state.search_keyword == ""

    def test_reset(self):
        """测试重置所有状态"""
        self.state.current_page = "practice"
        self.state.current_subject = "民法"
        self.state.current_question_index = 10
        self.state.exam_mode = True
        self.state.search_keyword = "test"
        
        callback = lambda field, value: None
        self.state.add_listener(callback)
        
        self.state.reset()
        
        assert self.state.current_page is None
        assert self.state.current_subject is None
        assert self.state.current_question_index == 0
        assert self.state.exam_mode is False
        assert self.state.search_keyword == ""
        assert len(self.state._listeners) == 0

    def test_notify_with_exception(self):
        """测试通知时监听者抛出异常"""
        def bad_callback(field, value):
            raise Exception("Test exception")
        
        self.state.add_listener(bad_callback)
        
        try:
            self.state.set_page("practice")
        except Exception:
            pytest.fail("状态通知不应抛出异常")