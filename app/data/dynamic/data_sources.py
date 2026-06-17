# -*- coding: utf-8 -*-
"""
数据源抽象接口
=====================
定义数据源抽象基类和各种数据源实现
支持本地文件、远程API、分科模块等多种数据源
"""

import json
import os
import importlib
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from .question_model import Question
from .format_adapter import QuestionFormatAdapter


class DataSource(ABC):
    """数据源抽象基类"""

    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self._questions: List[Question] = []
        self._version: Optional[str] = None
        self._subjects: List[str] = []
        self._loaded = False

    @abstractmethod
    def load(self) -> bool:
        """加载数据源"""
        pass

    @abstractmethod
    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        pass

    @abstractmethod
    def get_version(self) -> str:
        """获取版本号"""
        pass

    @abstractmethod
    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        pass

    @abstractmethod
    def update(self) -> bool:
        """更新数据源"""
        pass

    def is_loaded(self) -> bool:
        """检查是否已加载"""
        return self._loaded

    def get_name(self) -> str:
        """获取数据源名称"""
        return self.name

    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return self.config


class LocalJSONDataSource(DataSource):
    """本地 JSON 文件数据源"""

    def __init__(self, name: str, file_path: str, config: Dict[str, Any] = None):
        super().__init__(name, config)
        self.file_path = file_path

    def load(self) -> bool:
        """从 JSON 文件加载题目"""
        if not os.path.exists(self.file_path):
            return False

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)

            self._questions = QuestionFormatAdapter.convert_auto(
                raw_data,
                source=self.name
            )
            self._subjects = sorted(set(q.subject for q in self._questions))
            self._version = raw_data.get("version", "1.0")
            self._loaded = True
            return True
        except Exception:
            return False

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        if not self._loaded:
            self.load()

        if subject is None:
            return self._questions
        return [q for q in self._questions if q.subject == subject]

    def get_version(self) -> str:
        """获取版本号"""
        return self._version or "1.0"

    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        if not self._loaded:
            self.load()
        return self._subjects

    def update(self) -> bool:
        """重新加载数据源"""
        self._loaded = False
        return self.load()

    def save(self, questions: List[Question], version: str = "1.0") -> bool:
        """保存题目到 JSON 文件"""
        try:
            data = {
                "version": version,
                "questions": QuestionFormatAdapter.convert_to_dict(questions)
            }
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False


class LocalCSVDataSource(DataSource):
    """本地 CSV 文件数据源"""

    def __init__(self, name: str, file_path: str, config: Dict[str, Any] = None):
        super().__init__(name, config)
        self.file_path = file_path
        self.subject = config.get("subject", "")

    def load(self) -> bool:
        """从 CSV 文件加载题目"""
        if not os.path.exists(self.file_path):
            return False

        try:
            import csv
            rows = []
            with open(self.file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    rows.append(row)

            self._questions = QuestionFormatAdapter.convert_csv_format(
                rows,
                subject=self.subject,
                source=self.name
            )
            self._subjects = [self.subject] if self.subject else []
            self._version = "1.0"
            self._loaded = True
            return True
        except Exception:
            return False

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        if not self._loaded:
            self.load()

        if subject is None:
            return self._questions
        return [q for q in self._questions if q.subject == subject]

    def get_version(self) -> str:
        """获取版本号"""
        return self._version

    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        if not self._loaded:
            self.load()
        return self._subjects

    def update(self) -> bool:
        """重新加载数据源"""
        self._loaded = False
        return self.load()


class SubjectModuleDataSource(DataSource):
    """分科模块数据源（现有 questions/*.py）"""

    SUBJECT_MAP = {
        "minfa": "民法",
        "xingfa": "刑法",
        "xingzhengfa": "行政法",
        "shangfa": "商法",
        "jingjifa": "经济法",
        "xingssusongfa": "刑事诉讼法",
        "minsusongfa": "民事诉讼法",
        "lilunfa": "理论法",
        "guojifa": "国际法",
        "zhishichanquanfa": "知识产权法",
        "huanjingziyuanfa": "环境资源法",
        "laodongshebaofa": "劳动与社会保障法",
        "sifazhidu": "司法制度"
    }

    def __init__(self, name: str, module_name: str, config: Dict[str, Any] = None):
        super().__init__(name, config)
        self.module_name = module_name
        self.subject = self.SUBJECT_MAP.get(module_name, module_name)

    def load(self) -> bool:
        """从模块加载题目"""
        try:
            module = importlib.import_module(f"app.data.questions.{self.module_name}")
            raw_data = getattr(module, "questions", [])

            self._questions = QuestionFormatAdapter.convert_subject_module_format(
                raw_data,
                subject=self.subject,
                source=self.name
            )
            self._subjects = [self.subject]
            self._version = "1.0"
            self._loaded = True
            return True
        except Exception:
            return False

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        if not self._loaded:
            self.load()

        if subject is None:
            return self._questions
        return [q for q in self._questions if q.subject == subject]

    def get_version(self) -> str:
        """获取版本号"""
        return self._version

    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        if not self._loaded:
            self.load()
        return self._subjects

    def update(self) -> bool:
        """重新加载数据源（重新导入模块）"""
        if self.module_name in sys.modules:
            del sys.modules[self.module_name]
        self._loaded = False
        return self.load()


class RemoteAPIDataSource(DataSource):
    """远程 API 数据源"""

    def __init__(self, name: str, api_url: str, config: Dict[str, Any] = None):
        super().__init__(name, config)
        self.api_url = api_url
        self.timeout = config.get("timeout", 10)
        self.headers = config.get("headers", {})
        self.auth_token = config.get("auth_token", "")

    def load(self) -> bool:
        """从远程 API 加载题目"""
        try:
            import requests

            headers = dict(self.headers)
            if self.auth_token:
                headers["Authorization"] = f"Bearer {self.auth_token}"

            response = requests.get(self.api_url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            raw_data = response.json()

            self._questions = QuestionFormatAdapter.convert_remote_api_format(
                raw_data,
                source=self.name
            )
            self._subjects = sorted(set(q.subject for q in self._questions))
            self._version = raw_data.get("version", "1.0")
            self._loaded = True
            return True
        except Exception:
            return False

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        if not self._loaded:
            self.load()

        if subject is None:
            return self._questions
        return [q for q in self._questions if q.subject == subject]

    def get_version(self) -> str:
        """获取版本号"""
        return self._version or "1.0"

    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        if not self._loaded:
            self.load()
        return self._subjects

    def update(self) -> bool:
        """从远程 API 更新数据"""
        self._loaded = False
        return self.load()

    def check_update(self) -> Optional[str]:
        """检查是否有新版本"""
        try:
            import requests

            headers = dict(self.headers)
            if self.auth_token:
                headers["Authorization"] = f"Bearer {self.auth_token}"

            response = requests.get(
                f"{self.api_url}/version",
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            return data.get("version")
        except Exception:
            return None


class MainQuestionsDataSource(DataSource):
    """主题库数据源（app.data.questions）"""

    def __init__(self, name: str = "main", config: Dict[str, Any] = None):
        super().__init__(name, config)

    def load(self) -> bool:
        """从主题库加载题目"""
        try:
            from app.data import QUESTIONS

            self._questions = QuestionFormatAdapter.convert_main_format(
                QUESTIONS,
                source=self.name
            )
            self._subjects = sorted(set(q.subject for q in self._questions))
            self._version = "1.0"
            self._loaded = True
            return True
        except Exception:
            return False

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取题目列表"""
        if not self._loaded:
            self.load()

        if subject is None:
            return self._questions
        return [q for q in self._questions if q.subject == subject]

    def get_version(self) -> str:
        """获取版本号"""
        return self._version

    def get_subjects(self) -> List[str]:
        """获取科目列表"""
        if not self._loaded:
            self.load()
        return self._subjects

    def update(self) -> bool:
        """重新加载数据源"""
        self._loaded = False
        return self.load()


class DataSourceManager:
    """数据源管理器"""

    def __init__(self):
        self._sources: Dict[str, DataSource] = {}
        self._priority_order: List[str] = []

    def add_source(self, source: DataSource, priority: int = 0):
        """添加数据源"""
        self._sources[source.get_name()] = source
        self._priority_order.append(source.get_name())
        self._priority_order.sort(key=lambda x: self._sources[x].config.get("priority", 0), reverse=True)

    def remove_source(self, name: str):
        """移除数据源"""
        if name in self._sources:
            del self._sources[name]
            self._priority_order.remove(name)

    def get_source(self, name: str) -> Optional[DataSource]:
        """获取数据源"""
        return self._sources.get(name)

    def get_all_sources(self) -> List[DataSource]:
        """获取所有数据源"""
        return [self._sources[name] for name in self._priority_order]

    def load_all(self):
        """加载所有数据源"""
        for source in self.get_all_sources():
            source.load()

    def get_questions(self, subject: str = None) -> List[Question]:
        """获取合并后的题目列表（去重）"""
        all_questions = []
        seen_ids = set()

        for source in self.get_all_sources():
            questions = source.get_questions(subject)
            for q in questions:
                q_key = (q.id, q.subject)
                if q_key not in seen_ids:
                    seen_ids.add(q_key)
                    all_questions.append(q)

        return all_questions

    def get_subjects(self) -> List[str]:
        """获取所有科目列表"""
        subjects = set()
        for source in self.get_all_sources():
            subjects.update(source.get_subjects())
        return sorted(list(subjects))

    def get_version_info(self) -> Dict[str, str]:
        """获取各数据源版本信息"""
        info = {}
        for source in self.get_all_sources():
            info[source.get_name()] = source.get_version()
        return info

    def update_all(self) -> Dict[str, bool]:
        """更新所有数据源"""
        results = {}
        for source in self.get_all_sources():
            results[source.get_name()] = source.update()
        return results

    def get_source_count(self) -> int:
        """获取数据源数量"""
        return len(self._sources)


import sys

__all__ = [
    "DataSource",
    "LocalJSONDataSource",
    "LocalCSVDataSource",
    "SubjectModuleDataSource",
    "RemoteAPIDataSource",
    "MainQuestionsDataSource",
    "DataSourceManager"
]
