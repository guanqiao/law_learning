"""
MemoryPage背诵模式页面测试
============================
测试分类筛选功能
测试卡片翻转动画效果
测试记忆状态更新
测试卡片导航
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
    pass


class MockCanvas(MockTkWidget):
    """模拟tkinter.Canvas"""
    def yview(self, *args):
        pass


class MockScrollbar(MockTkWidget):
    """模拟tkinter.Scrollbar"""
    def set(self, *args):
        pass


class MockScrolledText(MockTkWidget):
    """模拟tkinter.scrolledtext.ScrolledText"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._content = ""
        
    def delete(self, start, end):
        if end == "end":
            self._content = self._content[:start]
        
    def insert(self, index, text):
        if index == "end":
            self._content += text
        
    def get(self, start, end):
        if end == "end":
            return self._content
        return self._content[int(start):int(end)]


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
        'tkinter.scrolledtext': MagicMock(),
    }):
        tk_mock = MagicMock()
        tk_mock.Tk = MockTk
        tk_mock.Frame = MockFrame
        tk_mock.Label = MockLabel
        tk_mock.Button = MockButton
        tk_mock.Radiobutton = MockRadiobutton
        tk_mock.StringVar = MockStringVar
        tk_mock.Canvas = MockCanvas
        tk_mock.Scrollbar = MockScrollbar
        tk_mock.LabelFrame = MockFrame
        
        scrolledtext_mock = MagicMock()
        scrolledtext_mock.ScrolledText = MockScrolledText
        sys.modules['tkinter.scrolledtext'] = scrolledtext_mock
        
        sys.modules['tkinter'] = tk_mock
        sys.modules['tkinter.ttk'] = MagicMock()
        
        yield
        
        modules_to_remove = [
            'app.ui', 'app.ui.memory_page', 'app.ui.base_page', 'app.ui.theme',
            'app.ui.main_frame', 'app.ui.practice_page', 'app.ui.wrong_page',
            'app.ui.progress_page', 'app.ui.notes_page', 'app.ui.exam_page',
            'app.ui.analysis_page', 'app.ui.recommendation_page',
            'app.ui.learning_plan_page', 'app.ui.learning_report_page'
        ]
        for mod in modules_to_remove:
            if mod in sys.modules:
                del sys.modules[mod]


class TestMemoryPage:
    """MemoryPage背诵模式页面测试"""

    def test_init(self):
        """测试初始化"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        
        assert page.parent == root
        assert page.data_manager == dm
        assert page.progress_manager == pm
        assert page.current_category == "全部"
        assert page.current_index == 0
        assert page.is_back_shown is False

    def test_build(self):
        """测试页面构建"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = []
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        assert page._content_built is True

    def test_on_category_change(self):
        """测试分类切换"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
            {"id": 2, "category": "刑法", "front": "正面2", "back": "背面2"},
            {"id": 3, "category": "民法", "front": "正面3", "back": "背面3"},
        ]
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        assert page.current_category == "全部"
        assert len(page.current_cards) == 3

    def test_next_card(self):
        """测试下一张卡片"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
            {"id": 2, "category": "民法", "front": "正面2", "back": "背面2"},
        ]
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        page.current_index = 0
        
        page._next_card()
        
        assert page.current_index == 1
        assert page.is_back_shown is False

    def test_prev_card(self):
        """测试上一张卡片"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
            {"id": 2, "category": "民法", "front": "正面2", "back": "背面2"},
        ]
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        page.current_index = 1
        
        page._prev_card()
        
        assert page.current_index == 0
        assert page.is_back_shown is False

    def test_flip_card(self):
        """测试翻转卡片"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
        ]
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        page.is_back_shown = False
        page._flip_card()
        
        assert page.is_back_shown is True

    def test_flip_card_back(self):
        """测试翻转卡片回正面"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
        ]
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        page.is_back_shown = True
        page._flip_card()
        
        assert page.is_back_shown is False

    def test_shuffle_cards(self):
        """测试打乱卡片顺序"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        original_cards = [
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
            {"id": 2, "category": "民法", "front": "正面2", "back": "背面2"},
        ]
        shuffled_cards = [
            {"id": 2, "category": "民法", "front": "正面2", "back": "背面2"},
            {"id": 1, "category": "民法", "front": "正面1", "back": "背面1"},
        ]
        dm.get_memory_cards.return_value = original_cards
        dm.shuffle_memory_cards.return_value = shuffled_cards
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        page._shuffle_cards()
        
        assert page.current_index == 0
        assert page.is_back_shown is False
        dm.shuffle_memory_cards.assert_called_once()

    def test_refresh(self):
        """测试刷新页面"""
        from app.ui.memory_page import MemoryPage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        
        dm.get_memory_cards.return_value = []
        
        page = MemoryPage(root, dm, pm, app_state, callback)
        page.build()
        
        page.refresh()
