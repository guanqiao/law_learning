# -*- coding: utf-8 -*-
"""
题库配置管理
=====================
实现配置文件管理，支持配置多个数据源
配置文件放在用户数据目录下，便于用户自定义
"""

import json
import os
import copy
from typing import Dict, Any, Optional
from .data_sources import (
    DataSource,
    LocalJSONDataSource,
    LocalCSVDataSource,
    SubjectModuleDataSource,
    RemoteAPIDataSource,
    MainQuestionsDataSource,
    DataSourceManager
)


class ConfigManager:
    """配置管理器"""

    DEFAULT_CONFIG = {
        "version": "1.0",
        "update_interval": 7,
        "auto_update": True,
        "sources": [
            {
                "name": "main",
                "type": "main",
                "enabled": True,
                "priority": 10
            }
        ]
    }

    SOURCE_TYPE_MAP = {
        "main": MainQuestionsDataSource,
        "module": SubjectModuleDataSource,
        "json": LocalJSONDataSource,
        "csv": LocalCSVDataSource,
        "api": RemoteAPIDataSource
    }

    def __init__(self, config_dir: str = None):
        """
        初始化配置管理器
        :param config_dir: 配置目录，默认用户数据目录
        """
        if config_dir is None:
            self.config_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app")
        else:
            self.config_dir = config_dir
        
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_file = os.path.join(self.config_dir, "question_bank_config.json")
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return copy.deepcopy(self.DEFAULT_CONFIG)
        return copy.deepcopy(self.DEFAULT_CONFIG)

    def _save_config(self) -> bool:
        """保存配置文件"""
        try:
            tmp_path = self.config_file + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.config_file)
            return True
        except Exception:
            return False

    def get_config(self) -> Dict[str, Any]:
        """获取完整配置"""
        return self._config

    def set_config(self, config: Dict[str, Any]) -> bool:
        """设置完整配置"""
        self._config = config
        return self._save_config()

    def get_update_interval(self) -> int:
        """获取更新间隔（天）"""
        return self._config.get("update_interval", 7)

    def set_update_interval(self, days: int) -> bool:
        """设置更新间隔（天）"""
        self._config["update_interval"] = days
        return self._save_config()

    def is_auto_update_enabled(self) -> bool:
        """检查是否启用自动更新"""
        return self._config.get("auto_update", True)

    def set_auto_update(self, enabled: bool) -> bool:
        """设置自动更新开关"""
        self._config["auto_update"] = enabled
        return self._save_config()

    def get_sources(self) -> list:
        """获取数据源配置列表"""
        return self._config.get("sources", [])

    def add_source(self, source_config: Dict[str, Any]) -> bool:
        """添加数据源配置"""
        sources = self._config.get("sources", [])
        for s in sources:
            if s.get("name") == source_config.get("name"):
                return False
        
        sources.append(source_config)
        self._config["sources"] = sources
        return self._save_config()

    def remove_source(self, name: str) -> bool:
        """移除数据源配置"""
        sources = self._config.get("sources", [])
        original_len = len(sources)
        self._config["sources"] = [s for s in sources if s.get("name") != name]
        if len(self._config["sources"]) != original_len:
            return self._save_config()
        return False

    def update_source(self, name: str, updates: Dict[str, Any]) -> bool:
        """更新数据源配置"""
        sources = self._config.get("sources", [])
        for s in sources:
            if s.get("name") == name:
                s.update(updates)
                self._config["sources"] = sources
                return self._save_config()
        return False

    def get_source_config(self, name: str) -> Optional[Dict[str, Any]]:
        """获取指定数据源配置"""
        for s in self._config.get("sources", []):
            if s.get("name") == name:
                return s
        return None

    def create_data_source(self, source_config: Dict[str, Any]) -> Optional[DataSource]:
        """根据配置创建数据源实例"""
        source_type = source_config.get("type")
        if source_type not in self.SOURCE_TYPE_MAP:
            return None

        source_class = self.SOURCE_TYPE_MAP[source_type]
        name = source_config.get("name", "")
        config = {k: v for k, v in source_config.items() if k not in ["name", "type", "enabled", "priority"]}
        config["priority"] = source_config.get("priority", 0)

        try:
            if source_type == "main":
                return source_class(name, config)
            elif source_type == "module":
                module_name = source_config.get("module_name", "")
                return source_class(name, module_name, config)
            elif source_type == "json":
                file_path = source_config.get("file_path", "")
                return source_class(name, file_path, config)
            elif source_type == "csv":
                file_path = source_config.get("file_path", "")
                return source_class(name, file_path, config)
            elif source_type == "api":
                api_url = source_config.get("api_url", "")
                return source_class(name, api_url, config)
        except Exception:
            return None

        return None

    def build_data_source_manager(self) -> DataSourceManager:
        """根据配置构建数据源管理器"""
        manager = DataSourceManager()
        
        for source_config in self._config.get("sources", []):
            if not source_config.get("enabled", True):
                continue
            
            source = self.create_data_source(source_config)
            if source:
                priority = source_config.get("priority", 0)
                manager.add_source(source, priority)
        
        return manager

    def reset_to_default(self) -> bool:
        """重置为默认配置"""
        self._config = copy.deepcopy(self.DEFAULT_CONFIG)
        return self._save_config()

    def get_config_file_path(self) -> str:
        """获取配置文件路径"""
        return self.config_file

    def export_config(self) -> Dict[str, Any]:
        """导出配置（用于备份）"""
        return self._config.copy()

    def import_config(self, config: Dict[str, Any]) -> bool:
        """导入配置（从备份恢复）"""
        if "version" not in config:
            return False
        self._config = config
        return self._save_config()


def get_default_config_path() -> str:
    """获取默认配置文件路径"""
    return os.path.join(os.path.expanduser("~"), ".law_exam_app", "question_bank_config.json")


def create_default_config(config_dir: str = None) -> bool:
    """创建默认配置文件"""
    config_manager = ConfigManager(config_dir)
    return config_manager._save_config()


__all__ = ["ConfigManager", "get_default_config_path", "create_default_config"]
