"""
WrongQuestionsPage错题本页面测试
================================
测试浏览模式下的错题列表渲染
测试重做模式下的答题流程
测试错题删除功能
测试科目筛选功能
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
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tk = MagicMock()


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
        
    def yview_scroll(self, *args):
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
        tk_mock.LabelFrame = MockFrame
        tk_mock.messagebox = MagicMock()
        
        sys.modules['tkinter'] = tk_mock
        sys.modules['tkinter.ttk'] = MagicMock()
        
        yield
        
        modules_to_remove = [
            'app.ui', 'app.ui.wrong_page', 'app.ui.base_page', 'app.ui.theme',
            'app.ui.main_frame', 'app.ui.practice_page', 'app.ui.progress_page',
            'app.ui.memory_page', 'app.ui.notes_page', 'app.ui.exam_page',
            'app.ui.analysis_page', 'app.ui.recommendation_page',
            'app.ui.learning_plan_page', 'app.ui.learning_report_page'
        ]
        for mod in modules_to_remove:
            if mod in sys.modules:
                del sys.modules[mod]


class TestWrongQuestionsPage:
    """WrongQuestionsPage错题本页面测试"""

    def test_init(self):
        """测试初始化"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        
        assert page.parent == root
        assert page.data_manager == dm
        assert page.progress_manager == pm
        assert page.mode == "browse"

    def test_build(self):
        """测试页面构建"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = []
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        
        assert page.mode == "browse"

    def test_mark_mastered(self):
        """测试标记已掌握（移除错题）"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "错题1", "options": [], "answer": "A"}
        ]
        pm.remove_wrong_question.return_value = True
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        
        page._mark_mastered("民法", 1)
        
        pm.remove_wrong_question.assert_called_once_with("民法", 1)

    def test_redo_all(self):
        """测试全部重做"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = [
            {"id": 1, "subject": "民法", "question": "错题1", "options": [], "answer": "A"},
            {"id": 2, "subject": "民法", "question": "错题2", "options": [], "answer": "B"}
        ]
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        
        page._redo_all()
        
        assert page.mode == "practice"
        assert len(page.practice_questions) == 2
        assert page.current_index == 0

    def test_redo_all_empty(self):
        """测试全部重做（空错题本）"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = []
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        
        page._redo_all()
        
        assert page.mode == "browse"

    def test_redo_single(self):
        """测试重做单个题目"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = []
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        
        question = {"id": 1, "subject": "民法", "question": "错题1", "options": [], "answer": "A"}
        page._redo_single(question)
        
        assert page.mode == "practice"
        assert len(page.practice_questions) == 1
        assert page.current_index == 0

    def test_refresh_browse_mode(self):
        """测试刷新浏览模式"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = []
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        page.mode = "browse"
        
        page.refresh()
        
        assert page.mode == "browse"

    def test_refresh_practice_mode(self):
        """测试刷新练习模式"""
        from app.ui.wrong_page import WrongQuestionsPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        pm.get_wrong_questions.return_value = []
        
        page = WrongQuestionsPage(root, dm, pm, app_state, callback)
        page.build()
        page.mode = "practice"
        page.practice_questions = []
        
        page.refresh()
        
        assert page.mode == "practice"
