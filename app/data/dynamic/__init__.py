# -*- coding: utf-8 -*-
"""
动态题库模块
=====================
提供动态获取法考题库的核心功能
- 标准题目数据模型
- 数据格式适配器
- 数据源抽象接口
- 题库更新机制
"""

from .question_model import Question, QuestionOption, generate_id, get_current_timestamp
from .format_adapter import QuestionFormatAdapter
from .data_sources import (
    DataSource,
    LocalJSONDataSource,
    LocalCSVDataSource,
    SubjectModuleDataSource,
    RemoteAPIDataSource,
    MainQuestionsDataSource,
    DataSourceManager
)
from .config_manager import ConfigManager, get_default_config_path, create_default_config
from .version_manager import VersionInfo, UpdateRecord, VersionManager, compare_versions
from .cache_manager import CacheEntry, CacheManager, QuestionCacheManager, get_cache_key_for_source
from .data_validator import ValidationError, DataValidator, DataCleaner

__all__ = [
    "Question",
    "QuestionOption",
    "QuestionFormatAdapter",
    "DataSource",
    "LocalJSONDataSource",
    "LocalCSVDataSource",
    "SubjectModuleDataSource",
    "RemoteAPIDataSource",
    "MainQuestionsDataSource",
    "DataSourceManager",
    "ConfigManager",
    "get_default_config_path",
    "create_default_config",
    "VersionInfo",
    "UpdateRecord",
    "VersionManager",
    "compare_versions",
    "CacheEntry",
    "CacheManager",
    "QuestionCacheManager",
    "get_cache_key_for_source",
    "ValidationError",
    "DataValidator",
    "DataCleaner",
    "generate_id",
    "get_current_timestamp"
]
