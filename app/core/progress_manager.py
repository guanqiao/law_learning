# 进度管理 - 用户数据持久化
"""
ProgressManager: 管理用户学习进度、错题、收藏、笔记
- 数据存储在 ~/.law_exam_app/ 目录下
- 支持 JSON 文件读写、向后兼容老版本数据
"""

import json
import os


class ProgressManager:
    """进度与用户数据管理器"""

    def __init__(self, data_dir=None):
        """
        :param data_dir: 用户数据目录，默认 ~/.law_exam_app
        """
        if data_dir is None:
            self.data_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app")
        else:
            self.data_dir = data_dir

        os.makedirs(self.data_dir, exist_ok=True)

        self.progress_file = os.path.join(self.data_dir, "progress.json")
        self.notes_file = os.path.join(self.data_dir, "notes.json")
        self.wrong_file = os.path.join(self.data_dir, "wrong_questions.json")
        self.favorites_file = os.path.join(self.data_dir, "favorites.json")

        # 初始化内存中的数据结构
        self.progress = self._load_progress()
        self.notes = self._load_json(self.notes_file, default={})
        self.wrong_questions = self._load_json(self.wrong_file, default=[])
        self.favorites = self._load_json(self.favorites_file, default=[])

    # -------- 私有工具方法 --------

    def _load_json(self, filepath, default=None):
        """安全加载 JSON 文件"""
        if default is None:
            default = {}
        if not os.path.exists(filepath):
            return default
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError, OSError):
            # 文件损坏或不可读时返回默认值，不崩溃
            return default

    def _save_json(self, filepath, data):
        """安全保存 JSON 文件"""
        try:
            tmp_path = filepath + ".tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, filepath)
            return True
        except (IOError, OSError):
            return False

    def _load_progress(self):
        """加载进度数据，支持新旧格式兼容"""
        data = self._load_json(self.progress_file, default=None)
        if data is None:
            return self._init_empty_progress()
        # 新版格式: 按科目记录
        if isinstance(data, dict) and "subjects" in data:
            return data
        # 旧版格式兼容: {subject: {total, completed, correct, wrong}}
        if isinstance(data, dict):
            result = self._init_empty_progress()
            for subj, info in data.items():
                if isinstance(info, dict):
                    result["subjects"][subj] = {
                        "total": info.get("total", 0),
                        "completed": info.get("completed", 0),
                        "correct": info.get("correct", 0),
                        "answered_ids": list(set(info.get("wrong", []) or []))
                    }
            return result
        return self._init_empty_progress()

    def _init_empty_progress(self):
        """初始化空的进度数据结构"""
        return {
            "version": "2.0",
            "subjects": {},
            "exam_history": []
        }

    # -------- 进度管理 --------

    def record_answer(self, question_id, subject, is_correct):
        """
        记录一次答题
        :param question_id: 题目ID
        :param subject: 科目名称
        :param is_correct: 是否答对
        """
        if subject not in self.progress["subjects"]:
            self.progress["subjects"][subject] = {
                "total": 0,
                "completed": 0,
                "correct": 0,
                "answered_ids": []
            }
        info = self.progress["subjects"][subject]
        info["total"] = max(info.get("total", 0), info.get("completed", 0) + 1)
        # 检查是否首次作答
        q_key = f"{subject}_{question_id}"
        first_answer = q_key not in info.get("answered_ids", [])
        if first_answer:
            info["completed"] = info.get("completed", 0) + 1
            info.setdefault("answered_ids", []).append(q_key)
            if is_correct:
                info["correct"] = info.get("correct", 0) + 1
        self.save_progress()

    def get_subject_progress(self, subject):
        """获取某科目的进度信息"""
        return self.progress["subjects"].get(subject, {
            "total": 0, "completed": 0, "correct": 0, "answered_ids": []
        })

    def get_overall_progress(self):
        """获取总体进度"""
        total_completed = 0
        total_correct = 0
        for subj, info in self.progress["subjects"].items():
            total_completed += info.get("completed", 0)
            total_correct += info.get("correct", 0)
        accuracy = 0.0
        if total_completed > 0:
            accuracy = (total_correct / total_completed) * 100
        return {
            "total_completed": total_completed,
            "total_correct": total_correct,
            "accuracy": accuracy
        }

    def get_all_progress(self):
        """获取所有科目的进度"""
        return self.progress["subjects"]

    def save_progress(self):
        """保存进度数据"""
        self._save_json(self.progress_file, self.progress)

    # -------- 错题管理 --------

    def add_wrong_question(self, question):
        """
        添加错题
        :param question: 题目 dict（包含 id, subject 等字段）
        """
        q_key = f"{question.get('subject', '')}_{question.get('id', 0)}"
        # 避免重复添加
        for wq in self.wrong_questions:
            if f"{wq.get('subject', '')}_{wq.get('id', 0)}" == q_key:
                return False
        self.wrong_questions.append(question)
        return self._save_json(self.wrong_file, self.wrong_questions)

    def remove_wrong_question(self, subject, question_id):
        """从错题本移除题目（标记为已掌握）"""
        q_key = f"{subject}_{question_id}"
        original_len = len(self.wrong_questions)
        self.wrong_questions = [
            wq for wq in self.wrong_questions
            if f"{wq.get('subject', '')}_{wq.get('id', 0)}" != q_key
        ]
        if len(self.wrong_questions) != original_len:
            self._save_json(self.wrong_file, self.wrong_questions)
            return True
        return False

    def get_wrong_questions(self, subject=None):
        """获取错题列表"""
        if subject is None:
            return self.wrong_questions
        return [wq for wq in self.wrong_questions if wq.get("subject") == subject]

    def get_wrong_count(self, subject=None):
        """获取错题数量"""
        return len(self.get_wrong_questions(subject))

    # -------- 收藏管理 --------

    def add_favorite(self, subject, question_id):
        """添加收藏"""
        q_key = f"{subject}_{question_id}"
        if q_key in self.favorites:
            return False
        self.favorites.append(q_key)
        return self._save_json(self.favorites_file, self.favorites)

    def remove_favorite(self, subject, question_id):
        """取消收藏"""
        q_key = f"{subject}_{question_id}"
        if q_key in self.favorites:
            self.favorites.remove(q_key)
            self._save_json(self.favorites_file, self.favorites)
            return True
        return False

    def toggle_favorite(self, subject, question_id):
        """切换收藏状态"""
        q_key = f"{subject}_{question_id}"
        if q_key in self.favorites:
            self.remove_favorite(subject, question_id)
            return False
        else:
            self.add_favorite(subject, question_id)
            return True

    def is_favorite(self, subject, question_id):
        """检查是否收藏"""
        return f"{subject}_{question_id}" in self.favorites

    def get_favorites(self):
        """获取收藏列表"""
        return self.favorites

    def get_favorite_count(self):
        """获取收藏数量"""
        return len(self.favorites)

    # -------- 笔记管理 --------

    def save_note(self, note_key, content):
        """
        保存笔记
        :param note_key: 笔记的唯一键（如 "民法_民事法律行为"）
        :param content: 笔记内容字符串
        """
        self.notes[note_key] = content
        return self._save_json(self.notes_file, self.notes)

    def get_note(self, note_key):
        """获取笔记内容"""
        return self.notes.get(note_key, "")

    def get_all_notes(self):
        """获取所有笔记"""
        return self.notes

    def get_note_count(self):
        """获取笔记数量"""
        return len(self.notes)

    def delete_note(self, note_key):
        """删除笔记"""
        if note_key in self.notes:
            del self.notes[note_key]
            self._save_json(self.notes_file, self.notes)
            return True
        return False

    # -------- 考试历史 --------

    def record_exam(self, exam_info):
        """
        记录一次模拟考试
        :param exam_info: {subject, question_count, correct_count, total_time, score}
        """
        from datetime import datetime
        exam_info["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.progress.setdefault("exam_history", []).append(exam_info)
        # 只保留最近 50 次
        if len(self.progress["exam_history"]) > 50:
            self.progress["exam_history"] = self.progress["exam_history"][-50:]
        self.save_progress()

    def get_exam_history(self):
        """获取考试历史"""
        return self.progress.get("exam_history", [])

    # -------- 数据管理 --------

    def export_all(self):
        """导出所有用户数据"""
        return {
            "progress": self.progress,
            "notes": self.notes,
            "wrong_questions": self.wrong_questions,
            "favorites": self.favorites,
            "data_dir": self.data_dir
        }

    def import_data(self, data):
        """导入用户数据"""
        if "progress" in data:
            self.progress = data["progress"]
            self.save_progress()
        if "notes" in data:
            self.notes = data["notes"]
            self._save_json(self.notes_file, self.notes)
        if "wrong_questions" in data:
            self.wrong_questions = data["wrong_questions"]
            self._save_json(self.wrong_file, self.wrong_questions)
        if "favorites" in data:
            self.favorites = data["favorites"]
            self._save_json(self.favorites_file, self.favorites)

    def reset_all(self):
        """清空所有用户数据"""
        self.progress = self._init_empty_progress()
        self.notes = {}
        self.wrong_questions = []
        self.favorites = []
        self.save_progress()
        self._save_json(self.notes_file, self.notes)
        self._save_json(self.wrong_file, self.wrong_questions)
        self._save_json(self.favorites_file, self.favorites)

    def get_data_dir(self):
        """获取用户数据目录路径"""
        return self.data_dir
