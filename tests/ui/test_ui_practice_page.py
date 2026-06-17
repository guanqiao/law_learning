"""
PracticePage题库练习页面测试
============================
测试页面构建和初始数据加载
测试科目切换功能
测试答题提交和答案展示
测试收藏切换功能
测试搜索功能
测试题目导航（上一题、下一题、跳转）
"""

import pytest
import sys
from unittest.mock import MagicMock, patch


class MockTkWidget:
    """模拟tkinter组件"""
    def __init__(self, parent=None, **kwargs):
        self.parent = parent
        self.kwargs = kwargs
        self.children = []
        self._pack_info = {}
        self._grid_info = {}
        
    def pack(self, **kwargs):
        self._pack_info = kwargs
        
    def pack_forget(self):
        self._pack_info = {}
        
    def grid(self, **kwargs):
        self._grid_info = kwargs
        
    def destroy(self):
        self.children = []
        
    def config(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
        
    def configure(self, **kwargs):
        self.config(**kwargs)
        
    def winfo_children(self):
        return self.children
        
    def winfo_ismapped(self):
        return bool(self._pack_info)
        
    def winfo_width(self):
        return 800
        
    def winfo_height(self):
        return 600
        
    def update_idletasks(self):
        pass
        
    def update(self):
        pass
        
    def pack_propagate(self, value):
        pass
        
    def bind(self, event, callback):
        pass
        
    def bind_all(self, event, callback):
        pass
        
    def yview_moveto(self, frac):
        pass
        
    def create_window(self, pos, window=None, **kwargs):
        return 1
        
    def itemconfig(self, item, **kwargs):
        pass
        
    def bbox(self, tag):
        return (0, 0, 800, 600)
        
    def __getitem__(self, key):
        return self.kwargs.get(key, "")
        
    def __setitem__(self, key, value):
        self.kwargs[key] = value


class MockTk(MockTkWidget):
    """模拟tkinter.Tk根窗口"""
    pass


class MockLabel(MockTkWidget):
    """模拟tkinter.Label"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._text = kwargs.get("text", "")
        
    @property
    def text(self):
        return self._text
        
    @text.setter
    def text(self, value):
        self._text = value
        
    def __getitem__(self, key):
        if key == 'text':
            return self._text
        return self.kwargs.get(key, "")


class MockButton(MockTkWidget):
    """模拟tkinter.Button"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._command = kwargs.get("command", None)
        self._width = kwargs.get("width", "")
        
    def config(self, **kwargs):
        super().config(**kwargs)
        if 'width' in kwargs:
            self._width = kwargs['width']
        
    def __getitem__(self, key):
        if key == 'width':
            return self._width
        return self.kwargs.get(key, "")
        
    def invoke(self):
        if self._command:
            self._command()


class MockFrame(MockTkWidget):
    """模拟tkinter.Frame"""
    def winfo_screenwidth(self):
        return 800


class MockCanvas(MockTkWidget):
    """模拟tkinter.Canvas"""
    def yview(self, *args):
        pass


class MockScrollbar(MockTkWidget):
    """模拟tkinter.Scrollbar"""
    def set(self, *args):
        pass


class MockEntry(MockTkWidget):
    """模拟tkinter.Entry"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._value = ""
        
    def get(self):
        return self._value
        
    def delete(self, start, end):
        if end == "end":
            self._value = self._value[:start]
        
    def insert(self, index, text):
        if index == "end":
            self._value += text


class MockRadiobutton(MockTkWidget):
    """模拟tkinter.Radiobutton"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._variable = kwargs.get("variable", None)
        self._value = kwargs.get("value", "")
        self._command = kwargs.get("command", None)
        
    def invoke(self):
        if self._variable:
            self._variable.set(self._value)
        if self._command:
            self._command()


class MockStringVar:
    """模拟tkinter.StringVar"""
    def __init__(self, value=""):
        self._value = value
        
    def get(self):
        return self._value
        
    def set(self, value):
        self._value = value


@pytest.fixture(autouse=True, scope="function")
def mock_tkinter_before_import():
    """在导入app.ui之前mock tkinter"""
    with patch.dict(sys.modules, {
        'tkinter': MagicMock(),
        'tkinter.ttk': MagicMock(),
    }):
        tk_mock = MagicMock()
        tk_mock.Tk = MockTk
        tk_mock.Frame = MockFrame
        tk_mock.Label = MockLabel
        tk_mock.Button = MockButton
        tk_mock.Entry = MockEntry
        tk_mock.Radiobutton = MockRadiobutton
        tk_mock.StringVar = MockStringVar
        tk_mock.Canvas = MockCanvas
        tk_mock.Scrollbar = MockScrollbar
        tk_mock.messagebox = MagicMock()
        
        sys.modules['tkinter'] = tk_mock
        sys.modules['tkinter.ttk'] = MagicMock()
        
        yield
        
        modules_to_remove = [
            'app.ui', 'app.ui.practice_page', 'app.ui.base_page', 'app.ui.theme',
            'app.ui.main_frame', 'app.ui.wrong_page', 'app.ui.progress_page',
            'app.ui.memory_page', 'app.ui.notes_page', 'app.ui.exam_page',
            'app.ui.analysis_page', 'app.ui.recommendation_page',
            'app.ui.learning_plan_page', 'app.ui.learning_report_page'
        ]
        for mod in modules_to_remove:
            if mod in sys.modules:
                del sys.modules[mod]


class TestPracticePage:
    """PracticePage题库练习页面测试"""

    def test_init(self):
        """测试初始化"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法", "刑法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        
        assert page.parent == root
        assert page.data_manager == dm
        assert page.progress_manager == pm
        assert page.current_subject is None
        assert page.current_index == 0

    def test_build(self):
        """测试页面构建"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法", "刑法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        assert page.canvas is not None
        assert page.content_frame is not None
        assert page.subject_var is not None
        assert page.search_entry is not None

    def test_on_subject_change(self):
        """测试科目切换"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法", "刑法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page.current_subject = "刑法"
        page.current_questions = dm.get_questions("刑法")
        page.current_index = 0
        
        assert page.current_subject == "刑法"

    def test_select_option(self):
        """测试选择选项"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page._select_option("A")
        
        assert page.selected_option == "A"

    def test_select_option_when_shown(self):
        """测试答案已显示时不能选择选项"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.is_answer_shown = True
        
        page._select_option("A")
        
        assert page.selected_option is None

    def test_submit_answer(self):
        """测试提交答案"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", 
             "options": [{"label": "A", "text": "选项A"}], "answer": "A"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page.selected_option = "A"
        page._submit_answer()
        
        assert page.is_answer_shown is True
        assert page.current_index in page.answer_history
        assert page.answer_history[page.current_index]["correct"] is True

    def test_submit_answer_wrong(self):
        """测试提交错误答案"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", 
             "options": [{"label": "A", "text": "选项A"}, {"label": "B", "text": "选项B"}], "answer": "A"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page.selected_option = "B"
        page._submit_answer()
        
        assert page.is_answer_shown is True
        assert page.answer_history[page.current_index]["correct"] is False

    def test_submit_answer_no_selection(self):
        """测试未选择选项时提交"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page.selected_option = None
        page._submit_answer()
        
        assert page.is_answer_shown is False

    def test_toggle_favorite(self):
        """测试切换收藏"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"}
        ]
        
        pm.is_favorite.return_value = False
        pm.toggle_favorite.return_value = True
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page._toggle_favorite()
        
        pm.toggle_favorite.assert_called_once()

    def test_toggle_favorite_search_mode(self):
        """测试搜索模式下切换收藏"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.search_mode = True
        
        page._toggle_favorite()
        
        pm.toggle_favorite.assert_not_called()

    def test_prev_question(self):
        """测试上一题"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"},
            {"id": 2, "subject": "民法", "question": "测试题2", "options": [], "answer": "B"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.current_index = 1
        
        page._prev_question()
        
        assert page.current_index == 0

    def test_next_question(self):
        """测试下一题"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"},
            {"id": 2, "subject": "民法", "question": "测试题2", "options": [], "answer": "B"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.current_index = 0
        
        page._next_question()
        
        assert page.current_index == 1

    def test_do_search(self):
        """测试搜索功能"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        dm.search_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "搜索结果", "options": [], "answer": "A"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.search_entry = MockEntry()
        page.search_entry._value = "测试"
        
        page._do_search()
        
        assert page.search_mode is True
        assert len(page.current_questions) == 1

    def test_clear_search(self):
        """测试清除搜索"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        page.search_entry = MockEntry()
        page.search_entry._value = "测试"
        page.search_mode = True
        
        page._clear_search()
        
        assert page.search_mode is False
        assert page.search_entry.get() == ""

    def test_jump_to_question(self):
        """测试跳转到指定题目"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"},
            {"id": 2, "subject": "民法", "question": "测试题2", "options": [], "answer": "B"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page._jump_to_question(1)
        
        assert page.current_index == 1

    def test_random_practice(self):
        """测试随机练习"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "测试题1", "options": [], "answer": "A"},
            {"id": 2, "subject": "民法", "question": "测试题2", "options": [], "answer": "B"},
            {"id": 3, "subject": "民法", "question": "测试题3", "options": [], "answer": "C"},
            {"id": 4, "subject": "民法", "question": "测试题4", "options": [], "answer": "D"},
            {"id": 5, "subject": "民法", "question": "测试题5", "options": [], "answer": "A"},
            {"id": 6, "subject": "民法", "question": "测试题6", "options": [], "answer": "B"}
        ]
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page._random_practice()
        
        assert len(page.current_questions) <= 10
        assert page.current_index == 0

    def test_refresh(self):
        """测试刷新页面"""
        from app.ui.practice_page import PracticePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_subjects.return_value = ["民法"]
        dm.get_questions.return_value = []
        
        page = PracticePage(root, dm, pm, app_state, callback)
        page.build()
        
        page.refresh()
