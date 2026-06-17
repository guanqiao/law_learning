# -*- coding: utf-8 -*-
"""
测试版本管理器
"""

import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from app.data.dynamic.version_manager import (
    VersionInfo,
    UpdateRecord,
    VersionManager,
    compare_versions
)


class TestVersionInfo(unittest.TestCase):
    """测试版本信息"""

    def test_init(self):
        """测试初始化"""
        vi = VersionInfo("1.0")
        self.assertEqual(vi.version, "1.0")
        self.assertIsNotNone(vi.updated_at)
        self.assertEqual(vi.question_count, 0)

    def test_init_with_params(self):
        """测试带参数初始化"""
        vi = VersionInfo("2.0", "2024-01-01T00:00:00", 100)
        self.assertEqual(vi.version, "2.0")
        self.assertEqual(vi.updated_at, "2024-01-01T00:00:00")
        self.assertEqual(vi.question_count, 100)

    def test_to_dict(self):
        """测试转换为字典"""
        vi = VersionInfo("1.0", "2024-01-01T00:00:00", 50)
        data = vi.to_dict()
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(data["updated_at"], "2024-01-01T00:00:00")
        self.assertEqual(data["question_count"], 50)

    def test_from_dict(self):
        """测试从字典创建"""
        data = {"version": "2.0", "updated_at": "2024-01-01T00:00:00", "question_count": 100}
        vi = VersionInfo.from_dict(data)
        self.assertEqual(vi.version, "2.0")
        self.assertEqual(vi.updated_at, "2024-01-01T00:00:00")
        self.assertEqual(vi.question_count, 100)

    def test_from_dict_defaults(self):
        """测试从字典创建（带默认值）"""
        data = {"version": "1.5"}
        vi = VersionInfo.from_dict(data)
        self.assertEqual(vi.version, "1.5")
        self.assertIsNotNone(vi.updated_at)
        self.assertEqual(vi.question_count, 0)


class TestCompareVersions(unittest.TestCase):
    """测试版本号比较"""

    def test_equal_versions(self):
        """测试相等版本"""
        self.assertEqual(compare_versions("1.0", "1.0"), 0)
        self.assertEqual(compare_versions("2.1.3", "2.1.3"), 0)

    def test_greater_version(self):
        """测试版本大于"""
        self.assertEqual(compare_versions("2.0", "1.0"), 1)
        self.assertEqual(compare_versions("1.1", "1.0"), 1)
        self.assertEqual(compare_versions("1.0.1", "1.0"), 1)
        self.assertEqual(compare_versions("3.0.0", "2.9.9"), 1)

    def test_lesser_version(self):
        """测试版本小于"""
        self.assertEqual(compare_versions("1.0", "2.0"), -1)
        self.assertEqual(compare_versions("1.0", "1.1"), -1)
        self.assertEqual(compare_versions("1.0", "1.0.1"), -1)
        self.assertEqual(compare_versions("2.9.9", "3.0.0"), -1)

    def test_version_comparison_operators(self):
        """测试版本比较运算符"""
        v1 = VersionInfo("1.0")
        v2 = VersionInfo("2.0")
        v3 = VersionInfo("1.0")
        
        self.assertTrue(v2 > v1)
        self.assertTrue(v1 < v2)
        self.assertTrue(v1 == v3)
        self.assertTrue(v1 >= v3)
        self.assertTrue(v1 <= v3)


class TestUpdateRecord(unittest.TestCase):
    """测试更新记录"""

    def test_init(self):
        """测试初始化"""
        record = UpdateRecord("1.0", "2024-01-01T00:00:00", "success")
        self.assertEqual(record.version, "1.0")
        self.assertEqual(record.update_time, "2024-01-01T00:00:00")
        self.assertEqual(record.status, "success")
        self.assertEqual(record.added, 0)
        self.assertEqual(record.updated, 0)
        self.assertEqual(record.removed, 0)
        self.assertEqual(record.error_message, "")

    def test_init_with_details(self):
        """测试带详细信息初始化"""
        record = UpdateRecord("2.0", "2024-01-01T00:00:00", "success", 10, 5, 2)
        self.assertEqual(record.added, 10)
        self.assertEqual(record.updated, 5)
        self.assertEqual(record.removed, 2)

    def test_init_with_error(self):
        """测试带错误信息初始化"""
        record = UpdateRecord("1.0", "2024-01-01T00:00:00", "failed", error_message="Network error")
        self.assertEqual(record.status, "failed")
        self.assertEqual(record.error_message, "Network error")

    def test_to_dict(self):
        """测试转换为字典"""
        record = UpdateRecord("1.0", "2024-01-01T00:00:00", "success", 10, 5, 2)
        data = record.to_dict()
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["added"], 10)
        self.assertEqual(data["updated"], 5)
        self.assertEqual(data["removed"], 2)

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "version": "2.0",
            "update_time": "2024-01-01T00:00:00",
            "status": "failed",
            "added": 0,
            "updated": 0,
            "removed": 0,
            "error_message": "Test error"
        }
        record = UpdateRecord.from_dict(data)
        self.assertEqual(record.version, "2.0")
        self.assertEqual(record.status, "failed")
        self.assertEqual(record.error_message, "Test error")


class TestVersionManager(unittest.TestCase):
    """测试版本管理器"""

    def setUp(self):
        """创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时目录"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_init_with_default_version(self):
        """测试初始化时使用默认版本"""
        vm = VersionManager(self.temp_dir)
        self.assertEqual(vm.get_current_version().version, "1.0")

    def test_set_current_version(self):
        """测试设置当前版本"""
        vm = VersionManager(self.temp_dir)
        result = vm.set_current_version("2.0", 100)
        self.assertTrue(result)
        self.assertEqual(vm.get_current_version().version, "2.0")
        self.assertEqual(vm.get_current_version().question_count, 100)

    def test_set_and_reload_version(self):
        """测试设置版本后重新加载"""
        vm1 = VersionManager(self.temp_dir)
        vm1.set_current_version("2.0", 100)
        
        vm2 = VersionManager(self.temp_dir)
        self.assertEqual(vm2.get_current_version().version, "2.0")
        self.assertEqual(vm2.get_current_version().question_count, 100)

    def test_get_update_history(self):
        """测试获取更新历史"""
        vm = VersionManager(self.temp_dir)
        history = vm.get_update_history()
        self.assertEqual(len(history), 0)

    def test_get_last_update_time(self):
        """测试获取上次更新时间"""
        vm = VersionManager(self.temp_dir)
        self.assertIsNone(vm.get_last_update_time())

    def test_get_update_status(self):
        """测试获取更新状态"""
        vm = VersionManager(self.temp_dir)
        status = vm.get_update_status()
        self.assertEqual(status["current_version"], "1.0")
        self.assertEqual(status["question_count"], 0)
        self.assertEqual(status["update_history_count"], 0)

    def test_is_update_needed_without_source(self):
        """测试判断是否需要更新（无数据源）"""
        vm = VersionManager(self.temp_dir)
        
        class MockSource:
            def get_version(self):
                return "1.0"
        
        result = vm.is_update_needed(MockSource())
        self.assertFalse(result)

    def test_is_update_needed_with_newer_version(self):
        """测试判断是否需要更新（有新版本）"""
        vm = VersionManager(self.temp_dir)
        
        class MockSource:
            def get_version(self):
                return "2.0"
        
        result = vm.is_update_needed(MockSource())
        self.assertTrue(result)


if __name__ == "__main__":
    unittest.main()
