# -*- coding: utf-8 -*-
"""
测试配置管理器
"""

import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from app.data.dynamic.config_manager import ConfigManager


class TestConfigManager(unittest.TestCase):
    """测试配置管理器"""

    def setUp(self):
        """创建临时配置目录"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时目录"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_init_with_default_config(self):
        """测试初始化时使用默认配置"""
        manager = ConfigManager(self.temp_dir)
        config = manager.get_config()
        self.assertEqual(config["version"], "1.0")
        self.assertEqual(config["update_interval"], 7)
        self.assertTrue(config["auto_update"])
        self.assertEqual(len(config["sources"]), 1)

    def test_save_and_load_config(self):
        """测试保存和加载配置"""
        manager = ConfigManager(self.temp_dir)
        
        config = manager.get_config()
        config["update_interval"] = 14
        config["auto_update"] = False
        manager.set_config(config)
        
        new_manager = ConfigManager(self.temp_dir)
        loaded_config = new_manager.get_config()
        self.assertEqual(loaded_config["update_interval"], 14)
        self.assertFalse(loaded_config["auto_update"])

    def test_get_update_interval(self):
        """测试获取更新间隔"""
        manager = ConfigManager(self.temp_dir)
        self.assertEqual(manager.get_update_interval(), 7)

    def test_set_update_interval(self):
        """测试设置更新间隔"""
        manager = ConfigManager(self.temp_dir)
        result = manager.set_update_interval(14)
        self.assertTrue(result)
        self.assertEqual(manager.get_update_interval(), 14)

    def test_is_auto_update_enabled(self):
        """测试检查自动更新状态"""
        manager = ConfigManager(self.temp_dir)
        self.assertTrue(manager.is_auto_update_enabled())

    def test_set_auto_update(self):
        """测试设置自动更新开关"""
        manager = ConfigManager(self.temp_dir)
        result = manager.set_auto_update(False)
        self.assertTrue(result)
        self.assertFalse(manager.is_auto_update_enabled())

    def test_get_sources(self):
        """测试获取数据源配置列表"""
        manager = ConfigManager(self.temp_dir)
        sources = manager.get_sources()
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["name"], "main")
        self.assertEqual(sources[0]["type"], "main")

    def test_add_source(self):
        """测试添加数据源配置"""
        manager = ConfigManager(self.temp_dir)
        source_config = {
            "name": "custom_json",
            "type": "json",
            "enabled": True,
            "priority": 5,
            "file_path": "custom_questions.json"
        }
        result = manager.add_source(source_config)
        self.assertTrue(result)
        
        sources = manager.get_sources()
        self.assertEqual(len(sources), 2)
        self.assertEqual(sources[1]["name"], "custom_json")

    def test_add_duplicate_source(self):
        """测试添加重复数据源"""
        manager = ConfigManager(self.temp_dir)
        source_config = {
            "name": "main",
            "type": "json",
            "enabled": True,
            "priority": 5
        }
        result = manager.add_source(source_config)
        self.assertFalse(result)

    def test_remove_source(self):
        """测试移除数据源配置"""
        manager = ConfigManager(self.temp_dir)
        result = manager.remove_source("main")
        self.assertTrue(result)
        
        sources = manager.get_sources()
        self.assertEqual(len(sources), 0)

    def test_remove_nonexistent_source(self):
        """测试移除不存在的数据源"""
        manager = ConfigManager(self.temp_dir)
        result = manager.remove_source("nonexistent")
        self.assertFalse(result)

    def test_update_source(self):
        """测试更新数据源配置"""
        manager = ConfigManager(self.temp_dir)
        result = manager.update_source("main", {"priority": 20, "enabled": False})
        self.assertTrue(result)
        
        source_config = manager.get_source_config("main")
        self.assertEqual(source_config["priority"], 20)
        self.assertFalse(source_config["enabled"])

    def test_update_nonexistent_source(self):
        """测试更新不存在的数据源"""
        manager = ConfigManager(self.temp_dir)
        result = manager.update_source("nonexistent", {"priority": 20})
        self.assertFalse(result)

    def test_get_source_config(self):
        """测试获取指定数据源配置"""
        manager = ConfigManager(self.temp_dir)
        source_config = manager.get_source_config("main")
        self.assertIsNotNone(source_config)
        self.assertEqual(source_config["name"], "main")

    def test_get_nonexistent_source_config(self):
        """测试获取不存在的数据源配置"""
        manager = ConfigManager(self.temp_dir)
        source_config = manager.get_source_config("nonexistent")
        self.assertIsNone(source_config)

    def test_create_data_source_main(self):
        """测试创建主数据源"""
        manager = ConfigManager(self.temp_dir)
        source_config = {
            "name": "main_test",
            "type": "main",
            "enabled": True,
            "priority": 10
        }
        source = manager.create_data_source(source_config)
        self.assertIsNotNone(source)
        self.assertEqual(source.get_name(), "main_test")

    def test_create_data_source_module(self):
        """测试创建模块数据源"""
        manager = ConfigManager(self.temp_dir)
        source_config = {
            "name": "minfa_test",
            "type": "module",
            "enabled": True,
            "priority": 5,
            "module_name": "minfa"
        }
        source = manager.create_data_source(source_config)
        self.assertIsNotNone(source)
        self.assertEqual(source.get_name(), "minfa_test")

    def test_create_data_source_invalid_type(self):
        """测试创建无效类型的数据源"""
        manager = ConfigManager(self.temp_dir)
        source_config = {
            "name": "invalid_test",
            "type": "invalid_type",
            "enabled": True
        }
        source = manager.create_data_source(source_config)
        self.assertIsNone(source)

    def test_build_data_source_manager(self):
        """测试构建数据源管理器"""
        manager = ConfigManager(self.temp_dir)
        ds_manager = manager.build_data_source_manager()
        self.assertIsNotNone(ds_manager)
        self.assertEqual(ds_manager.get_source_count(), 1)

    def test_build_data_source_manager_with_disabled(self):
        """测试构建数据源管理器（包含禁用的数据源）"""
        manager = ConfigManager(self.temp_dir)
        manager.update_source("main", {"enabled": False})
        ds_manager = manager.build_data_source_manager()
        self.assertEqual(ds_manager.get_source_count(), 0)

    def test_reset_to_default(self):
        """测试重置为默认配置"""
        manager = ConfigManager(self.temp_dir)
        manager.set_update_interval(14)
        manager.set_auto_update(False)
        manager.remove_source("main")
        
        result = manager.reset_to_default()
        self.assertTrue(result)
        
        config = manager.get_config()
        self.assertEqual(config["update_interval"], 7)
        self.assertTrue(config["auto_update"])
        self.assertEqual(len(config["sources"]), 1)

    def test_export_config(self):
        """测试导出配置"""
        manager = ConfigManager(self.temp_dir)
        exported = manager.export_config()
        self.assertEqual(exported["version"], "1.0")
        exported["update_interval"] = 14
        config = manager.get_config()
        self.assertEqual(config["update_interval"], 7)

    def test_import_config(self):
        """测试导入配置"""
        manager = ConfigManager(self.temp_dir)
        new_config = {
            "version": "2.0",
            "update_interval": 30,
            "auto_update": False,
            "sources": []
        }
        result = manager.import_config(new_config)
        self.assertTrue(result)
        
        config = manager.get_config()
        self.assertEqual(config["version"], "2.0")
        self.assertEqual(config["update_interval"], 30)
        self.assertFalse(config["auto_update"])

    def test_import_invalid_config(self):
        """测试导入无效配置"""
        manager = ConfigManager(self.temp_dir)
        invalid_config = {"update_interval": 30}
        result = manager.import_config(invalid_config)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
