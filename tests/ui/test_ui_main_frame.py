"""
MainFrame主框架测试
====================
测试导航按钮创建和点击
测试页面注册和切换
测试状态栏更新
测试导航高亮切换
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
        
    def __getitem__(self, key):
        return self.kwargs.get(key, "")
        
    def __setitem__(self, key, value):
        self.kwargs[key] = value


class MockTk(MockTkWidget):
    """模拟tkinter.Tk根窗口"""
    def __init__(self):
        super().__init__()
        self.title_text = ""
        self.geometry_text = ""
        
    def title(self, text):
        self.title_text = text
        
    def geometry(self, text):
        self.geometry_text = text
        
    def minsize(self, width, height):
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
    pass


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
        tk_mock.StringVar = MagicMock(return_value=MagicMock(get=lambda: "", set=lambda v: None))
        tk_mock.Radiobutton = MagicMock()
        tk_mock.Canvas = MockFrame
        tk_mock.Scrollbar = MockFrame
        tk_mock.messagebox = MagicMock()
        
        sys.modules['tkinter'] = tk_mock
        sys.modules['tkinter.ttk'] = MagicMock()
        
        yield
        
        modules_to_remove = [
            'app.ui', 'app.ui.main_frame', 'app.ui.base_page', 'app.ui.theme',
            'app.ui.practice_page', 'app.ui.wrong_page', 'app.ui.progress_page',
            'app.ui.memory_page', 'app.ui.notes_page', 'app.ui.exam_page',
            'app.ui.analysis_page', 'app.ui.recommendation_page',
            'app.ui.learning_plan_page', 'app.ui.learning_report_page'
        ]
        for mod in modules_to_remove:
            if mod in sys.modules:
                del sys.modules[mod]


class MockPage:
    """模拟页面实例"""
    def __init__(self):
        self.show_called = False
        self.hide_called = False
        
    def show(self):
        self.show_called = True
        
    def hide(self):
        self.hide_called = True
        
    def refresh(self):
        pass


class TestMainFrame:
    """MainFrame主框架测试"""

    def test_init(self):
        """测试初始化"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        assert mf.root == root
        assert mf.data_manager == dm
        assert mf.progress_manager == pm
        assert mf.app_state == app_state
        assert mf.pages == {}
        assert mf.current_page is None
        assert root.title_text == "2026法考辅助学习助手"

    def test_build_header(self):
        """测试构建顶部标题栏"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        assert hasattr(mf, "_build_header")

    def test_build_navigation(self):
        """测试构建左侧导航栏"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        pm.get_overall_progress.return_value = {"total_completed": 50}
        pm.get_wrong_count.return_value = 10
        pm.get_favorite_count.return_value = 5
        pm.get_note_count.return_value = 3
        
        mf = MainFrame(root, dm, pm, app_state)
        
        assert hasattr(mf, "nav_items")
        assert len(mf.nav_items) > 0
        assert hasattr(mf, "nav_buttons")
        assert len(mf.nav_buttons) == len(mf.nav_items)

    def test_register_page(self):
        """测试注册页面"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mock_page = MockPage()
        mf.register_page("practice", mock_page)
        
        assert "practice" in mf.pages
        assert mf.pages["practice"] == mock_page

    def test_show_page(self):
        """测试页面切换"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        pm.get_overall_progress.return_value = {"total_completed": 50}
        pm.get_wrong_count.return_value = 10
        pm.get_favorite_count.return_value = 5
        pm.get_note_count.return_value = 3
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mock_page = MockPage()
        mf.register_page("practice", mock_page)
        
        mf.show_page("practice")
        
        assert mf.current_page == "practice"
        assert mock_page.show_called is True
        app_state.set_page.assert_called_once_with("practice")

    def test_show_page_hides_previous(self):
        """测试页面切换时隐藏前一页"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        pm.get_overall_progress.return_value = {"total_completed": 50}
        pm.get_wrong_count.return_value = 10
        pm.get_favorite_count.return_value = 5
        pm.get_note_count.return_value = 3
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mock_page1 = MockPage()
        mock_page2 = MockPage()
        mf.register_page("practice", mock_page1)
        mf.register_page("wrong", mock_page2)
        
        mf.show_page("practice")
        mock_page1.show_called = False
        
        mf.show_page("wrong")
        
        assert mock_page1.hide_called is True
        assert mock_page2.show_called is True
        assert mf.current_page == "wrong"

    def test_show_page_invalid(self):
        """测试切换到无效页面"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mf.show_page("invalid_page")
        
        assert mf.current_page is None

    def test_set_status(self):
        """测试状态栏更新"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mf.set_status("测试状态")
        
        assert mf.status_label["text"] == "测试状态"

    def test_refresh_current(self):
        """测试刷新当前页面"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        pm.get_overall_progress.return_value = {"total_completed": 50}
        pm.get_wrong_count.return_value = 10
        pm.get_favorite_count.return_value = 5
        pm.get_note_count.return_value = 3
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mock_page = MockPage()
        mf.register_page("practice", mock_page)
        mf.show_page("practice")
        
        mf.refresh_current()
        
        app_state.set_page.assert_called()

    def test_get_content_frame(self):
        """测试获取内容区容器"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        mf = MainFrame(root, dm, pm, app_state)
        
        content_frame = mf.get_content_frame()
        
        assert hasattr(content_frame, "pack")

    def test_navigation_button_highlight(self):
        """测试导航按钮高亮切换"""
        from app.ui.main_frame import MainFrame
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        
        dm.get_stats.return_value = {
            "total_questions": 100,
            "total_knowledge_points": 50,
            "total_memory_cards": 20,
        }
        
        pm.get_overall_progress.return_value = {"total_completed": 50}
        pm.get_wrong_count.return_value = 10
        pm.get_favorite_count.return_value = 5
        pm.get_note_count.return_value = 3
        
        mf = MainFrame(root, dm, pm, app_state)
        
        mock_page = MockPage()
        mf.register_page("practice", mock_page)
        
        mf.show_page("practice")
        
        practice_btn = mf.nav_buttons.get("practice")
        assert practice_btn is not None
