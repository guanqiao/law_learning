import pytest
from app.core.progress_manager import ProgressManager


class TestProgressManager:
    """ProgressManager单元测试"""

    def test_initialization(self, temp_data_dir):
        """测试初始化"""
        pm = ProgressManager(data_dir=temp_data_dir)
        assert pm.data_dir == temp_data_dir
        assert pm.progress is not None
        assert pm.notes is not None
        assert pm.wrong_questions is not None
        assert pm.favorites is not None

    def test_record_answer_correct(self, mock_progress_manager):
        """测试记录正确答题"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        
        progress = pm.get_subject_progress("民法")
        assert progress["completed"] == 1
        assert progress["correct"] == 1
        assert progress["total"] >= 1

    def test_record_answer_wrong(self, mock_progress_manager):
        """测试记录错误答题"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", False)
        
        progress = pm.get_subject_progress("民法")
        assert progress["completed"] == 1
        assert progress["correct"] == 0
        assert progress["total"] >= 1

    def test_record_answer_duplicate(self, mock_progress_manager):
        """测试重复答题不重复计数"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        pm.record_answer(1, "民法", False)
        
        progress = pm.get_subject_progress("民法")
        assert progress["completed"] == 1
        assert progress["correct"] == 1

    def test_get_overall_progress(self, mock_progress_manager):
        """测试获取总体进度"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        pm.record_answer(2, "民法", False)
        pm.record_answer(1, "刑法", True)
        
        overall = pm.get_overall_progress()
        assert overall["total_completed"] == 3
        assert overall["total_correct"] == 2
        assert overall["accuracy"] > 0

    def test_get_all_progress(self, mock_progress_manager):
        """测试获取所有科目进度"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        pm.record_answer(1, "刑法", False)
        
        all_progress = pm.get_all_progress()
        assert "民法" in all_progress
        assert "刑法" in all_progress

    def test_add_wrong_question(self, mock_progress_manager):
        """测试添加错题"""
        pm = mock_progress_manager
        question = {"id": 1, "subject": "民法", "question": "测试题"}
        
        result = pm.add_wrong_question(question)
        assert result is True
        assert pm.get_wrong_count() == 1

    def test_add_wrong_question_duplicate(self, mock_progress_manager):
        """测试添加重复错题"""
        pm = mock_progress_manager
        question = {"id": 1, "subject": "民法", "question": "测试题"}
        
        pm.add_wrong_question(question)
        result = pm.add_wrong_question(question)
        assert result is False
        assert pm.get_wrong_count() == 1

    def test_remove_wrong_question(self, mock_progress_manager):
        """测试移除错题"""
        pm = mock_progress_manager
        question = {"id": 1, "subject": "民法", "question": "测试题"}
        
        pm.add_wrong_question(question)
        result = pm.remove_wrong_question("民法", 1)
        assert result is True
        assert pm.get_wrong_count() == 0

    def test_remove_wrong_question_not_found(self, mock_progress_manager):
        """测试移除不存在的错题"""
        pm = mock_progress_manager
        result = pm.remove_wrong_question("民法", 999)
        assert result is False

    def test_get_wrong_questions_by_subject(self, mock_progress_manager):
        """测试按科目获取错题"""
        pm = mock_progress_manager
        pm.add_wrong_question({"id": 1, "subject": "民法", "question": "题1"})
        pm.add_wrong_question({"id": 2, "subject": "刑法", "question": "题2"})
        pm.add_wrong_question({"id": 3, "subject": "民法", "question": "题3"})
        
        assert pm.get_wrong_count("民法") == 2
        assert pm.get_wrong_count("刑法") == 1
        assert pm.get_wrong_count() == 3

    def test_add_favorite(self, mock_progress_manager):
        """测试添加收藏"""
        pm = mock_progress_manager
        result = pm.add_favorite("民法", 1)
        assert result is True
        assert pm.get_favorite_count() == 1

    def test_add_favorite_duplicate(self, mock_progress_manager):
        """测试添加重复收藏"""
        pm = mock_progress_manager
        pm.add_favorite("民法", 1)
        result = pm.add_favorite("民法", 1)
        assert result is False

    def test_remove_favorite(self, mock_progress_manager):
        """测试移除收藏"""
        pm = mock_progress_manager
        pm.add_favorite("民法", 1)
        result = pm.remove_favorite("民法", 1)
        assert result is True
        assert pm.get_favorite_count() == 0

    def test_toggle_favorite(self, mock_progress_manager):
        """测试切换收藏状态"""
        pm = mock_progress_manager
        
        result = pm.toggle_favorite("民法", 1)
        assert result is True
        assert pm.is_favorite("民法", 1)
        
        result = pm.toggle_favorite("民法", 1)
        assert result is False
        assert not pm.is_favorite("民法", 1)

    def test_is_favorite(self, mock_progress_manager):
        """测试检查收藏状态"""
        pm = mock_progress_manager
        pm.add_favorite("民法", 1)
        assert pm.is_favorite("民法", 1) is True
        assert pm.is_favorite("民法", 2) is False

    def test_save_note(self, mock_progress_manager):
        """测试保存笔记"""
        pm = mock_progress_manager
        result = pm.save_note("民法_知识点1", "笔记内容")
        assert result is True
        assert pm.get_note("民法_知识点1") == "笔记内容"

    def test_get_note_not_found(self, mock_progress_manager):
        """测试获取不存在的笔记"""
        pm = mock_progress_manager
        assert pm.get_note("不存在的key") == ""

    def test_delete_note(self, mock_progress_manager):
        """测试删除笔记"""
        pm = mock_progress_manager
        pm.save_note("民法_知识点1", "笔记内容")
        result = pm.delete_note("民法_知识点1")
        assert result is True
        assert pm.get_note("民法_知识点1") == ""

    def test_record_exam(self, mock_progress_manager):
        """测试记录考试"""
        pm = mock_progress_manager
        exam_info = {
            "subject": "民法",
            "question_count": 20,
            "correct_count": 15,
            "total_time": 300,
            "score": 75
        }
        
        pm.record_exam(exam_info)
        history = pm.get_exam_history()
        assert len(history) == 1
        assert history[0]["subject"] == "民法"
        assert "timestamp" in history[0]

    def test_export_import_data(self, mock_progress_manager):
        """测试数据导入导出"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        pm.add_wrong_question({"id": 1, "subject": "民法", "question": "错题"})
        pm.add_favorite("民法", 1)
        pm.save_note("民法_知识点1", "笔记")
        
        exported = pm.export_all()
        
        pm2 = ProgressManager(data_dir=mock_progress_manager.data_dir + "_import")
        pm2.import_data(exported)
        
        assert pm2.get_subject_progress("民法")["completed"] == 1
        assert pm2.get_wrong_count() == 1
        assert pm2.get_favorite_count() == 1
        assert pm2.get_note("民法_知识点1") == "笔记"

    def test_reset_all(self, mock_progress_manager):
        """测试重置所有数据"""
        pm = mock_progress_manager
        pm.record_answer(1, "民法", True)
        pm.add_wrong_question({"id": 1, "subject": "民法", "question": "错题"})
        pm.add_favorite("民法", 1)
        pm.save_note("民法_知识点1", "笔记")
        
        pm.reset_all()
        
        assert pm.get_overall_progress()["total_completed"] == 0
        assert pm.get_wrong_count() == 0
        assert pm.get_favorite_count() == 0
        assert pm.get_note_count() == 0

    def test_get_data_dir(self, temp_data_dir):
        """测试获取数据目录"""
        pm = ProgressManager(data_dir=temp_data_dir)
        assert pm.get_data_dir() == temp_data_dir

    def test_load_old_format_progress(self, temp_data_dir):
        """测试加载旧格式进度数据"""
        import json
        import os
        
        old_data = {
            "民法": {"total": 10, "completed": 5, "correct": 3, "wrong": [1, 2]}
        }
        
        progress_file = os.path.join(temp_data_dir, "progress.json")
        with open(progress_file, "w", encoding="utf-8") as f:
            json.dump(old_data, f)
        
        pm = ProgressManager(data_dir=temp_data_dir)
        progress = pm.get_subject_progress("民法")
        assert progress["completed"] == 5
        assert progress["correct"] == 3

    def test_load_corrupted_file(self, temp_data_dir):
        """测试加载损坏文件"""
        import os
        
        progress_file = os.path.join(temp_data_dir, "progress.json")
        with open(progress_file, "w", encoding="utf-8") as f:
            f.write("invalid json")
        
        pm = ProgressManager(data_dir=temp_data_dir)
        assert pm.progress is not None
        assert pm.progress["version"] == "2.0"

    def test_save_json_failure(self, temp_data_dir, monkeypatch):
        """测试保存失败时的错误处理"""
        import os
        
        def mock_open(*args, **kwargs):
            raise IOError("Permission denied")
        
        monkeypatch.setattr("builtins.open", mock_open)
        
        pm = ProgressManager(data_dir=temp_data_dir)
        result = pm._save_json("test.json", {})
        assert result is False