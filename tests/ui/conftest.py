"""
UI测试fixture配置
====================
提供tkinter测试所需的基础fixture：
- 隐藏的root窗口（或mock的root）
- Mock服务（DataManager、ProgressManager、AppState）
- 页面创建辅助函数
"""

import pytest
from unittest.mock import MagicMock, patch, create_autospec


class MockTkWidget:
    """模拟tkinter组件"""
    def __init__(self, parent=None, **kwargs):
        self.parent = parent
        self.kwargs = kwargs
        self.children = []
        self._pack_info = {}
        self._grid_info = {}
        self._wm_info = {}
        self._var = None
        self._text = ""
        self._callback = None
        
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
        
    def winfo_containing(self, x, y):
        return self
        
    def update_idletasks(self):
        pass
        
    def update(self):
        pass
        
    def bind(self, event, callback):
        pass
        
    def bind_all(self, event, callback):
        pass
        
    def yview_moveto(self, frac):
        pass
        
    def yview_scroll(self, units, what):
        pass
        
    def create_window(self, pos, window=None, **kwargs):
        return 1
        
    def itemconfig(self, item, **kwargs):
        pass
        
    def bbox(self, tag):
        return (0, 0, 800, 600)
        
    def pack_propagate(self, value):
        pass
        
    def cget(self, key):
        return self.kwargs.get(key, "")
        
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
        
    def configure(self, **kwargs):
        pass
        
    def withdraw(self):
        pass
        
    def mainloop(self):
        pass


class MockLabel(MockTkWidget):
    """模拟tkinter.Label"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._text = kwargs.get("text", "")
        
    @property
    def text(self):
        return self._text


class MockButton(MockTkWidget):
    """模拟tkinter.Button"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._command = kwargs.get("command", None)
        
    def invoke(self):
        if self._command:
            self._command()


class MockFrame(MockTkWidget):
    """模拟tkinter.Frame"""
    pass


class MockCanvas(MockTkWidget):
    """模拟tkinter.Canvas"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._scrollregion = None
        
    def config(self, **kwargs):
        if "scrollregion" in kwargs:
            self._scrollregion = kwargs["scrollregion"]
        super().config(**kwargs)


class MockScrollbar(MockTkWidget):
    """模拟tkinter.Scrollbar"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        
    def set(self, *args):
        pass
        
    def config(self, **kwargs):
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
        else:
            self._value = self._value[:start] + self._value[end:]
        
    def insert(self, index, text):
        if index == "end":
            self._value += text
        else:
            self._value = self._value[:index] + text + self._value[index:]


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


class MockProgressbar(MockTkWidget):
    """模拟ttk.Progressbar"""
    def __init__(self, parent=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._value = 0
        
    def __setitem__(self, key, value):
        if key == "value":
            self._value = value
        super().__setitem__(key, value)
        
    def __getitem__(self, key):
        if key == "value":
            return self._value
        return super().__getitem__(key)


@pytest.fixture(scope="function")
def mock_tkinter():
    """Mock tkinter模块"""
    with patch('tkinter.Tk', new=MockTk):
        with patch('tkinter.Frame', new=MockFrame):
            with patch('tkinter.Label', new=MockLabel):
                with patch('tkinter.Button', new=MockButton):
                    with patch('tkinter.Entry', new=MockEntry):
                        with patch('tkinter.Radiobutton', new=MockRadiobutton):
                            with patch('tkinter.StringVar', new=MockStringVar):
                                with patch('tkinter.Canvas', new=MockCanvas):
                                    with patch('tkinter.Scrollbar', new=MockScrollbar):
                                        with patch('tkinter.ttk.Progressbar', new=MockProgressbar):
                                            with patch('tkinter.messagebox') as mock_msgbox:
                                                mock_msgbox.showwarning = MagicMock()
                                                mock_msgbox.showinfo = MagicMock()
                                                mock_msgbox.askyesno = MagicMock(return_value=True)
                                                yield


@pytest.fixture(scope="function")
def root(mock_tkinter):
    """创建一个mock的tkinter根窗口"""
    from app.ui.theme import WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
    root = MockTk()
    root.title("2026法考辅助学习助手")
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
    root.configure(bg="#f5f6fa")
    return root


@pytest.fixture(scope="function")
def mock_data_manager():
    """创建Mock的DataManager"""
    dm = MagicMock()
    
    dm.get_subjects.return_value = ["民法", "刑法", "行政法"]
    dm.get_questions.return_value = [
        {
            "id": 1,
            "subject": "民法",
            "type": "单选",
            "question": "下列关于民法基本原则的说法，正确的是？",
            "options": [
                {"label": "A", "text": "平等原则是民法的首要原则"},
                {"label": "B", "text": "自愿原则不受任何限制"},
                {"label": "C", "text": "公平原则与等价有偿原则是同一概念"},
                {"label": "D", "text": "诚实信用原则不适用于物权关系"},
            ],
            "answer": "A",
            "explanation": "平等原则是民法的首要原则，体现了法律面前人人平等的理念。",
            "chapter": "第一章",
            "knowledge_point": "民法基本原则",
        },
        {
            "id": 2,
            "subject": "民法",
            "type": "多选",
            "question": "民事法律行为的有效要件包括？",
            "options": [
                {"label": "A", "text": "行为人具有相应的民事行为能力"},
                {"label": "B", "text": "意思表示真实"},
                {"label": "C", "text": "不违反法律、行政法规的强制性规定"},
                {"label": "D", "text": "不违背公序良俗"},
            ],
            "answer": "ABCD",
            "explanation": "民事法律行为的有效要件包括：行为能力、意思表示真实、合法性、公序良俗。",
            "chapter": "第二章",
            "knowledge_point": "民事法律行为",
        },
    ]
    dm.search_questions.return_value = []
    dm.get_stats.return_value = {
        "total_questions": 100,
        "total_knowledge_points": 50,
        "total_memory_cards": 20,
    }
    dm.get_memory_cards.return_value = [
        {
            "front": "什么是民法的平等原则？",
            "back": "平等原则是指民事主体在民事活动中的法律地位一律平等。",
            "category": "民法",
            "tags": ["基本原则"],
        },
        {
            "front": "民事法律行为的定义是什么？",
            "back": "民事法律行为是民事主体通过意思表示设立、变更、终止民事法律关系的行为。",
            "category": "民法",
            "tags": ["民事法律行为"],
        },
    ]
    dm.shuffle_memory_cards.return_value = []
    
    return dm


@pytest.fixture(scope="function")
def mock_progress_manager():
    """创建Mock的ProgressManager"""
    pm = MagicMock()
    
    pm.get_overall_progress.return_value = {
        "total_completed": 50,
        "total_correct": 40,
        "accuracy": 80.0,
    }
    pm.get_wrong_count.return_value = 10
    pm.get_favorite_count.return_value = 5
    pm.get_note_count.return_value = 3
    pm.get_subject_progress.return_value = {
        "completed": 20,
        "correct": 18,
        "accuracy": 90.0,
    }
    pm.get_wrong_questions.return_value = [
        {
            "id": 1,
            "subject": "民法",
            "question": "测试错题1",
            "options": ["A. 选项1", "B. 选项2"],
            "answer": "A",
        }
    ]
    pm.is_favorite.return_value = False
    pm.toggle_favorite.return_value = True
    pm.record_answer.return_value = None
    pm.add_wrong_question.return_value = None
    pm.remove_wrong_question.return_value = True
    pm.reset_all.return_value = None
    
    return pm


@pytest.fixture(scope="function")
def mock_app_state():
    """创建Mock的AppState"""
    app_state = MagicMock()
    app_state.get_page.return_value = "practice"
    app_state.set_page.return_value = None
    
    return app_state


@pytest.fixture(scope="function")
def mock_status_callback():
    """创建Mock的状态栏回调函数"""
    return MagicMock()


def click_button(btn):
    """模拟点击按钮"""
    btn.invoke()


def get_widget_by_name(parent, name):
    """根据名称查找子组件"""
    for child in parent.children:
        if str(child) == name:
            return child
        result = get_widget_by_name(child, name)
        if result:
            return result
    return None


def find_widget_by_type(parent, widget_type):
    """根据类型查找子组件"""
    for child in parent.children:
        if isinstance(child, widget_type):
            yield child
        yield from find_widget_by_type(child, widget_type)


def update_gui(root):
    """更新GUI以处理事件"""
    root.update_idletasks()
    root.update()
