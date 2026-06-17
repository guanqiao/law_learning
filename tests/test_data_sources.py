# -*- coding: utf-8 -*-
"""
测试数据源抽象接口
"""

import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from app.data.dynamic.data_sources import (
    DataSourceManager,
    MainQuestionsDataSource,
    SubjectModuleDataSource,
    LocalJSONDataSource,
    LocalCSVDataSource
)


class TestMainQuestionsDataSource(unittest.TestCase):
    """测试主题库数据源"""

    def test_load(self):
        """测试加载主题库"""
        source = MainQuestionsDataSource("main_test")
        result = source.load()
        self.assertTrue(result)
        self.assertTrue(source.is_loaded())

    def test_get_questions(self):
        """测试获取题目"""
        source = MainQuestionsDataSource("main_test")
        source.load()
        questions = source.get_questions()
        self.assertGreater(len(questions), 0)

    def test_get_questions_by_subject(self):
        """测试按科目获取题目"""
        source = MainQuestionsDataSource("main_test")
        source.load()
        questions = source.get_questions("民法")
        self.assertGreater(len(questions), 0)
        for q in questions:
            self.assertEqual(q.subject, "民法")

    def test_get_subjects(self):
        """测试获取科目列表"""
        source = MainQuestionsDataSource("main_test")
        source.load()
        subjects = source.get_subjects()
        self.assertGreater(len(subjects), 0)
        self.assertIn("民法", subjects)
        self.assertIn("刑法", subjects)

    def test_get_version(self):
        """测试获取版本号"""
        source = MainQuestionsDataSource("main_test")
        source.load()
        version = source.get_version()
        self.assertEqual(version, "1.0")


class TestSubjectModuleDataSource(unittest.TestCase):
    """测试分科模块数据源"""

    def test_load_minfa(self):
        """测试加载民法模块"""
        source = SubjectModuleDataSource("minfa_test", "minfa")
        result = source.load()
        self.assertTrue(result)
        self.assertTrue(source.is_loaded())
        self.assertEqual(source.subject, "民法")

    def test_load_xingfa(self):
        """测试加载刑法模块"""
        source = SubjectModuleDataSource("xingfa_test", "xingfa")
        result = source.load()
        self.assertTrue(result)
        self.assertEqual(source.subject, "刑法")

    def test_get_questions(self):
        """测试获取题目"""
        source = SubjectModuleDataSource("minfa_test", "minfa")
        source.load()
        questions = source.get_questions()
        self.assertGreater(len(questions), 0)

    def test_get_subjects(self):
        """测试获取科目列表"""
        source = SubjectModuleDataSource("minfa_test", "minfa")
        source.load()
        subjects = source.get_subjects()
        self.assertEqual(subjects, ["民法"])


class TestLocalJSONDataSource(unittest.TestCase):
    """测试本地JSON数据源"""

    def setUp(self):
        """创建临时JSON文件"""
        self.temp_dir = tempfile.mkdtemp()
        self.json_file = os.path.join(self.temp_dir, "questions.json")
        self.sample_data = {
            "version": "1.0",
            "questions": [
                {
                    "id": 1,
                    "subject": "民法",
                    "question": "测试题目",
                    "options": [
                        {"label": "A", "text": "选项A"},
                        {"label": "B", "text": "选项B"}
                    ],
                    "answer": "A",
                    "explanation": "答案解析"
                }
            ]
        }

    def tearDown(self):
        """清理临时文件"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_load_valid_json(self):
        """测试加载有效的JSON文件"""
        import json
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(self.sample_data, f)

        source = LocalJSONDataSource("json_test", self.json_file)
        result = source.load()
        self.assertTrue(result)
        self.assertTrue(source.is_loaded())

    def test_get_questions(self):
        """测试获取题目"""
        import json
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(self.sample_data, f)

        source = LocalJSONDataSource("json_test", self.json_file)
        source.load()
        questions = source.get_questions()
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0].subject, "民法")
        self.assertTrue(questions[0].is_valid())

    def test_get_version(self):
        """测试获取版本号"""
        import json
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(self.sample_data, f)

        source = LocalJSONDataSource("json_test", self.json_file)
        source.load()
        version = source.get_version()
        self.assertEqual(version, "1.0")

    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        source = LocalJSONDataSource("json_test", "nonexistent.json")
        result = source.load()
        self.assertFalse(result)

    def test_save(self):
        """测试保存题目"""
        import json
        source = LocalJSONDataSource("json_test", self.json_file)
        
        from app.data.dynamic.question_model import Question, QuestionOption
        questions = [
            Question(
                id=1,
                subject="民法",
                question="测试题",
                options=[QuestionOption(label="A", text="选项A")],
                answer="A",
                explanation="解析"
            )
        ]
        
        result = source.save(questions, "2.0")
        self.assertTrue(result)
        
        with open(self.json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data["version"], "2.0")
        self.assertEqual(len(data["questions"]), 1)


class TestLocalCSVDataSource(unittest.TestCase):
    """测试本地CSV数据源"""

    def setUp(self):
        """创建临时CSV文件"""
        self.temp_dir = tempfile.mkdtemp()
        self.csv_file = os.path.join(self.temp_dir, "questions.csv")

    def tearDown(self):
        """清理临时文件"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_load_valid_csv(self):
        """测试加载有效的CSV文件"""
        import csv
        with open(self.csv_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["id", "subject", "question", "options", "answer", "explanation"])
            writer.writerow(["1", "民法", "测试题", "A. 选项A;B. 选项B", "A", "解析"])

        source = LocalCSVDataSource("csv_test", self.csv_file, {"subject": "民法"})
        result = source.load()
        self.assertTrue(result)
        self.assertTrue(source.is_loaded())

    def test_get_questions(self):
        """测试获取题目"""
        import csv
        with open(self.csv_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["id", "subject", "question", "options", "answer", "explanation"])
            writer.writerow(["1", "民法", "测试题", "A. 选项A;B. 选项B", "A", "解析"])

        source = LocalCSVDataSource("csv_test", self.csv_file, {"subject": "民法"})
        source.load()
        questions = source.get_questions()
        self.assertEqual(len(questions), 1)


class TestDataSourceManager(unittest.TestCase):
    """测试数据源管理器"""

    def test_add_source(self):
        """测试添加数据源"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        self.assertEqual(manager.get_source_count(), 1)
        self.assertEqual(manager.get_source("main_test"), source)

    def test_remove_source(self):
        """测试移除数据源"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.remove_source("main_test")
        self.assertEqual(manager.get_source_count(), 0)
        self.assertIsNone(manager.get_source("main_test"))

    def test_load_all(self):
        """测试加载所有数据源"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.load_all()
        self.assertTrue(source.is_loaded())

    def test_get_questions(self):
        """测试获取合并后的题目"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.load_all()
        questions = manager.get_questions()
        self.assertGreater(len(questions), 0)

    def test_get_questions_by_subject(self):
        """测试按科目获取题目"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.load_all()
        questions = manager.get_questions("民法")
        self.assertGreater(len(questions), 0)
        for q in questions:
            self.assertEqual(q.subject, "民法")

    def test_get_subjects(self):
        """测试获取所有科目"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.load_all()
        subjects = manager.get_subjects()
        self.assertGreater(len(subjects), 0)
        self.assertIn("民法", subjects)

    def test_get_version_info(self):
        """测试获取版本信息"""
        manager = DataSourceManager()
        source = MainQuestionsDataSource("main_test")
        manager.add_source(source)
        manager.load_all()
        info = manager.get_version_info()
        self.assertIn("main_test", info)
        self.assertEqual(info["main_test"], "1.0")

    def test_multiple_sources(self):
        """测试多个数据源"""
        manager = DataSourceManager()
        source1 = MainQuestionsDataSource("main_test")
        source2 = SubjectModuleDataSource("minfa_test", "minfa")
        manager.add_source(source1, priority=10)
        manager.add_source(source2, priority=5)
        manager.load_all()
        
        questions = manager.get_questions()
        self.assertGreater(len(questions), 0)
        
        subjects = manager.get_subjects()
        self.assertGreater(len(subjects), 0)


if __name__ == "__main__":
    unittest.main()
