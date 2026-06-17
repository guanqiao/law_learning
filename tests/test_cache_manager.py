# -*- coding: utf-8 -*-
"""
测试缓存管理器
"""

import sys
import os
import tempfile
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from app.data.dynamic.cache_manager import (
    CacheEntry,
    CacheManager,
    QuestionCacheManager
)
from app.data.dynamic.question_model import Question, QuestionOption


class TestCacheEntry(unittest.TestCase):
    """测试缓存条目"""

    def test_init(self):
        """测试初始化"""
        entry = CacheEntry("test_key", {"data": "value"}, time.time() + 1000)
        self.assertEqual(entry.key, "test_key")
        self.assertEqual(entry.data, {"data": "value"})
        self.assertFalse(entry.is_expired())

    def test_is_expired(self):
        """测试过期检查"""
        expired_entry = CacheEntry("test_key", {}, time.time() - 1000)
        self.assertTrue(expired_entry.is_expired())
        
        valid_entry = CacheEntry("test_key", {}, time.time() + 1000)
        self.assertFalse(valid_entry.is_expired())

    def test_get_ttl(self):
        """测试获取剩余时间"""
        entry = CacheEntry("test_key", {}, time.time() + 100)
        ttl = entry.get_ttl()
        self.assertTrue(0 < ttl <= 100)

    def test_to_dict(self):
        """测试转换为字典"""
        entry = CacheEntry("test_key", {"version": 1}, 1000.0, "test_source")
        data = entry.to_dict()
        self.assertEqual(data["key"], "test_key")
        self.assertEqual(data["source"], "test_source")

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "key": "test_key",
            "data": {"version": 1},
            "expires_at": time.time() + 1000,
            "source": "test_source"
        }
        entry = CacheEntry.from_dict(data)
        self.assertEqual(entry.key, "test_key")
        self.assertEqual(entry.source, "test_source")


class TestCacheManager(unittest.TestCase):
    """测试缓存管理器"""

    def setUp(self):
        """创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时目录"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_init(self):
        """测试初始化"""
        cm = CacheManager(self.temp_dir)
        self.assertEqual(len(cm.get_keys()), 0)

    def test_set_and_get(self):
        """测试设置和获取缓存"""
        cm = CacheManager(self.temp_dir)
        test_data = {"key": "value", "number": 123}
        
        result = cm.set("test_key", test_data)
        self.assertTrue(result)
        
        retrieved = cm.get("test_key")
        self.assertEqual(retrieved, test_data)

    def test_get_nonexistent(self):
        """测试获取不存在的缓存"""
        cm = CacheManager(self.temp_dir)
        result = cm.get("nonexistent")
        self.assertIsNone(result)

    def test_delete(self):
        """测试删除缓存"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"})
        self.assertTrue(cm.exists("test_key"))
        
        result = cm.delete("test_key")
        self.assertTrue(result)
        self.assertFalse(cm.exists("test_key"))

    def test_delete_nonexistent(self):
        """测试删除不存在的缓存"""
        cm = CacheManager(self.temp_dir)
        result = cm.delete("nonexistent")
        self.assertFalse(result)

    def test_exists(self):
        """测试检查缓存存在"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"})
        self.assertTrue(cm.exists("test_key"))
        self.assertFalse(cm.exists("nonexistent"))

    def test_expired_cache(self):
        """测试过期缓存"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"}, ttl=1)
        
        time.sleep(2)
        
        result = cm.get("test_key")
        self.assertIsNone(result)
        self.assertFalse(cm.exists("test_key"))

    def test_get_expires_at(self):
        """测试获取过期时间"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"})
        
        expires_at = cm.get_expires_at("test_key")
        self.assertIsNotNone(expires_at)
        self.assertTrue(expires_at > time.time())

    def test_get_source(self):
        """测试获取缓存来源"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"}, source="api")
        
        source = cm.get_source("test_key")
        self.assertEqual(source, "api")

    def test_clear(self):
        """测试清空缓存"""
        cm = CacheManager(self.temp_dir)
        cm.set("key1", {"data": "value1"})
        cm.set("key2", {"data": "value2"})
        
        result = cm.clear()
        self.assertTrue(result)
        self.assertEqual(len(cm.get_keys()), 0)

    def test_cleanup(self):
        """测试缓存清理"""
        cm = CacheManager(self.temp_dir)
        cm.set("valid_key", {"data": "value"})
        cm.set("expired_key", {"data": "value"}, ttl=1)
        
        time.sleep(2)
        
        stats = cm.cleanup()
        self.assertEqual(stats["expired_cleaned"], 1)
        self.assertEqual(stats["remaining"], 1)

    def test_get_stats(self):
        """测试获取统计信息"""
        cm = CacheManager(self.temp_dir)
        cm.set("test_key", {"data": "value"})
        
        stats = cm.get_stats()
        self.assertEqual(stats["total_entries"], 1)
        self.assertEqual(stats["expired_entries"], 0)

    def test_get_keys(self):
        """测试获取所有键"""
        cm = CacheManager(self.temp_dir)
        cm.set("key1", {"data": "value1"})
        cm.set("key2", {"data": "value2"})
        
        keys = cm.get_keys()
        self.assertEqual(len(keys), 2)
        self.assertIn("key1", keys)
        self.assertIn("key2", keys)


class TestQuestionCacheManager(unittest.TestCase):
    """测试题目缓存管理器"""

    def setUp(self):
        """创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时目录"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_cache_questions(self):
        """测试缓存题目列表"""
        qcm = QuestionCacheManager(self.temp_dir)
        
        questions = [
            Question(
                id=1,
                subject="民法",
                type="单选",
                question="测试题目1",
                options=[
                    QuestionOption(label="A", text="选项A"),
                    QuestionOption(label="B", text="选项B")
                ],
                answer="A",
                explanation="解析1"
            )
        ]
        
        result = qcm.cache_questions(questions, "main")
        self.assertTrue(result)

    def test_get_cached_questions(self):
        """测试获取缓存的题目列表"""
        qcm = QuestionCacheManager(self.temp_dir)
        
        questions = [
            Question(
                id=1,
                subject="民法",
                type="单选",
                question="测试题目1",
                options=[
                    QuestionOption(label="A", text="选项A"),
                    QuestionOption(label="B", text="选项B")
                ],
                answer="A",
                explanation="解析1"
            )
        ]
        
        qcm.cache_questions(questions, "main")
        cached = qcm.get_cached_questions("main")
        
        self.assertIsNotNone(cached)
        self.assertEqual(len(cached), 1)
        self.assertEqual(cached[0].id, 1)
        self.assertEqual(cached[0].subject, "民法")
        self.assertEqual(len(cached[0].options), 2)

    def test_cache_subjects(self):
        """测试缓存科目列表"""
        qcm = QuestionCacheManager(self.temp_dir)
        subjects = ["民法", "刑法", "行政法"]
        
        result = qcm.cache_subjects(subjects)
        self.assertTrue(result)

    def test_get_cached_subjects(self):
        """测试获取缓存的科目列表"""
        qcm = QuestionCacheManager(self.temp_dir)
        subjects = ["民法", "刑法", "行政法"]
        
        qcm.cache_subjects(subjects)
        cached = qcm.get_cached_subjects()
        
        self.assertIsNotNone(cached)
        self.assertEqual(cached, subjects)

    def test_invalidate_source_cache(self):
        """测试使数据源缓存失效"""
        qcm = QuestionCacheManager(self.temp_dir)
        
        questions = [Question(id=1, subject="民法", type="单选", question="测试", 
                             options=[QuestionOption(label="A", text="选项")], answer="A")]
        qcm.cache_source_questions("main", questions)
        
        self.assertTrue(qcm.exists("questions_all_main"))
        
        result = qcm.invalidate_source_cache("main")
        self.assertTrue(result)
        self.assertFalse(qcm.exists("questions_all_main"))

    def test_invalidate_all(self):
        """测试使所有题目缓存失效"""
        qcm = QuestionCacheManager(self.temp_dir)
        
        questions = [Question(id=1, subject="民法", type="单选", question="测试",
                             options=[QuestionOption(label="A", text="选项")], answer="A")]
        qcm.cache_questions(questions, "main")
        qcm.cache_subjects(["民法", "刑法"])
        
        self.assertTrue(qcm.exists("questions_all_main"))
        self.assertTrue(qcm.exists("subjects_list"))
        
        result = qcm.invalidate_all()
        self.assertTrue(result)
        self.assertFalse(qcm.exists("questions_all_main"))
        self.assertFalse(qcm.exists("subjects_list"))


if __name__ == "__main__":
    unittest.main()
