"""
BasePage基类单元测试
====================
测试页面显示/隐藏/刷新/销毁功能
测试便捷方法（create_title、create_button、set_status等）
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
        
    def pack(self, **kwargs):
        self._pack_info = kwargs
        
    def pack_forget(self):
        self._pack_info = {}
        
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
        
    def __getitem__(self, key):
        return self.kwargs.get(key, "")
        
    def __setitem__(self, key, value):
        self.kwargs[key] = value


class MockTk(MockTkWidget):
    """模拟tkinter.Tk根窗口"""
    pass


class MockLabel(MockTkWidget):
    """模拟tkinter.Label"""
    pass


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
        
        if 'app.ui' in sys.modules:
            del sys.modules['app.ui']
        if 'app.ui.base_page' in sys.modules:
            del sys.modules['app.ui.base_page']
        if 'app.ui.theme' in sys.modules:
            del sys.modules['app.ui.theme']


class TestBasePage:
    """BasePage基类测试"""

    def test_init(self):
        """测试初始化"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)

        assert page.parent == root
        assert page.data_manager == dm
        assert page.progress_manager == pm
        assert page.app_state == app_state
        assert page.on_status_update == callback
        assert page._content_built is False
        assert hasattr(page, "frame")

    def test_show(self):
        """测试页面显示"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        class TestPage(BasePage):
            def build(self):
                pass

        page = TestPage(root, dm, pm, app_state, callback)
        page.show()

        assert page._content_built is True

    def test_hide(self):
        """测试页面隐藏"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        class TestPage(BasePage):
            def build(self):
                pass

        page = TestPage(root, dm, pm, app_state, callback)
        page.show()
        page.hide()

    def test_refresh(self):
        """测试页面刷新"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        class TestPage(BasePage):
            def build(self):
                pass

        page = TestPage(root, dm, pm, app_state, callback)
        page.show()
        page.refresh()

    def test_destroy(self):
        """测试页面销毁"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        class TestPage(BasePage):
            def build(self):
                pass

        page = TestPage(root, dm, pm, app_state, callback)
        page.show()
        page.destroy()

    def test_set_status(self):
        """测试状态栏更新"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        page.set_status("测试状态")

        callback.assert_called_once_with("测试状态")

    def test_set_status_no_callback(self):
        """测试无回调时的状态栏更新"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()

        page = BasePage(root, dm, pm, app_state, None)
        page.set_status("测试状态")

    def test_create_title(self):
        """测试创建标题"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        title_frame = page.create_title(root, "测试标题", "副标题")

        assert hasattr(title_frame, "winfo_children")

    def test_create_title_no_subtitle(self):
        """测试创建无副标题的标题"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        title_frame = page.create_title(root, "测试标题")

        assert hasattr(title_frame, "winfo_children")

    def test_create_separator(self):
        """测试创建分隔线"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        separator = page.create_separator(root)

        assert hasattr(separator, "pack")

    def test_create_button_primary(self):
        """测试创建主按钮"""
        from app.ui.base_page import BasePage
        from app.ui.theme import COLORS
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", style="primary")

        assert hasattr(btn, "invoke")
        assert btn["text"] == "测试按钮"
        assert btn["bg"] == COLORS["primary"]
        assert btn["fg"] == COLORS["white"]

    def test_create_button_secondary(self):
        """测试创建次要按钮"""
        from app.ui.base_page import BasePage
        from app.ui.theme import COLORS
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", style="secondary")

        assert hasattr(btn, "invoke")
        assert btn["bg"] == COLORS["light_gray"]
        assert btn["fg"] == COLORS["text_main"]

    def test_create_button_success(self):
        """测试创建成功按钮"""
        from app.ui.base_page import BasePage
        from app.ui.theme import COLORS
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", style="success")

        assert hasattr(btn, "invoke")
        assert btn["bg"] == COLORS["success"]

    def test_create_button_danger(self):
        """测试创建危险按钮"""
        from app.ui.base_page import BasePage
        from app.ui.theme import COLORS
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", style="danger")

        assert hasattr(btn, "invoke")
        assert btn["bg"] == COLORS["danger"]

    def test_create_button_with_width(self):
        """测试创建指定宽度的按钮"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", width=10)

        assert hasattr(btn, "invoke")
        assert btn["width"] == 10

    def test_create_button_default_style(self):
        """测试创建默认样式按钮"""
        from app.ui.base_page import BasePage
        from app.ui.theme import COLORS
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮")

        assert hasattr(btn, "invoke")
        assert btn["bg"] == COLORS["primary"]

    def test_create_button_with_command(self):
        """测试创建带命令的按钮"""
        from app.ui.base_page import BasePage
        
        root = MockTk()
        dm = MagicMock()
        pm = MagicMock()
        app_state = MagicMock()
        callback = MagicMock()
        cmd = MagicMock()

        page = BasePage(root, dm, pm, app_state, callback)
        btn = page.create_button(root, "测试按钮", command=cmd)

        btn.invoke()
        cmd.assert_called_once()
