# -*- coding: utf-8 -*-
"""
应用状态管理器
=================================
AppState: 全局应用状态管理器
- 记录当前页面、当前科目、当前题目索引等运行时状态
- 提供状态变化回调通知
"""


class AppState:
    """应用全局状态管理器"""

    def __init__(self):
        self.current_page = None          # 当前页面名称
        self.current_subject = None       # 当前选中科目
        self.current_question_index = 0   # 当前题目索引
        self.current_kp_index = 0         # 当前知识点索引
        self.current_memory_index = 0     # 当前背诵卡片索引
        self.current_knowledge_point = None  # 当前知识点名称（用于联动）

        # 背诵模式状态
        self.memory_show_back = False

        # 模拟考试状态
        self.exam_mode = False
        self.exam_settings = None          # {subject, count, time_limit}       
        self.exam_questions = []
        self.exam_answers = {}
        self.exam_start_time = None
        self.exam_time_remaining = 0
        self.exam_finished = False

        # 错题练习模式
        self.wrong_mode = False

        # 搜索状态
        self.search_keyword = ""

        # 状态变化回调
        self._listeners = []

    # -------- 状态变化通知 --------

    def add_listener(self, callback):
        """添加状态变化监听者"""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def remove_listener(self, callback):
        """移除监听者"""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify(self, changed_field, new_value):
        """通知所有监听者状态变化"""
        for cb in self._listeners:
            try:
                cb(changed_field, new_value)
            except Exception:
                pass  # 单个监听失败不影响其他

    # -------- 页面状态 --------

    def set_page(self, page_name):
        self.current_page = page_name
        self._notify("current_page", page_name)

    # -------- 科目状态 --------

    def set_subject(self, subject):
        self.current_subject = subject
        self.current_question_index = 0
        self.current_kp_index = 0
        self._notify("current_subject", subject)

    # -------- 题库练习状态 --------

    def set_question_index(self, index):
        self.current_question_index = index
        self._notify("question_index", index)

    def next_question(self):
        self.current_question_index += 1
        self._notify("question_index", self.current_question_index)

    def prev_question(self):
        if self.current_question_index > 0:
            self.current_question_index -= 1
            self._notify("question_index", self.current_question_index)

    # -------- 知识点状态 --------

    def set_kp_index(self, index):
        self.current_kp_index = index
        self._notify("kp_index", index)

    def set_current_knowledge_point(self, kp_name):
        """设置当前知识点名称（用于页面联动）"""
        self.current_knowledge_point = kp_name
        self._notify("current_knowledge_point", kp_name)

    # -------- 背诵模式状态 --------

    def set_memory_index(self, index):
        self.current_memory_index = index
        self.memory_show_back = False
        self._notify("memory_index", index)

    def toggle_memory_back(self):
        self.memory_show_back = not self.memory_show_back
        self._notify("memory_show_back", self.memory_show_back)

    def next_memory_card(self):
        self.current_memory_index += 1
        self.memory_show_back = False
        self._notify("memory_index", self.current_memory_index)

    def prev_memory_card(self):
        if self.current_memory_index > 0:
            self.current_memory_index -= 1
            self.memory_show_back = False
            self._notify("memory_index", self.current_memory_index)

    # -------- 模拟考试状态 --------

    def start_exam(self, settings, questions):
        """开始模拟考试"""
        self.exam_mode = True
        self.exam_settings = settings
        self.exam_questions = questions
        self.exam_answers = {}
        self.exam_start_time = None
        self.exam_time_remaining = settings.get("time_limit", 0)
        self.exam_finished = False
        self._notify("exam_started", settings)

    def submit_exam_answer(self, index, answer):
        """提交单题答案"""
        self.exam_answers[index] = answer

    def finish_exam(self):
        """结束考试"""
        self.exam_finished = True
        self._notify("exam_finished", True)

    def reset_exam(self):
        """重置考试状态"""
        self.exam_mode = False
        self.exam_settings = None
        self.exam_questions = []
        self.exam_answers = {}
        self.exam_finished = False
        self._notify("exam_reset", True)

    # -------- 搜索状态 --------

    def set_search_keyword(self, keyword):
        self.search_keyword = keyword or ""
        self._notify("search_keyword", self.search_keyword)

    # -------- 重置 --------

    def reset(self):
        """重置所有状态"""
        self.__init__()