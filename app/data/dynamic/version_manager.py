# -*- coding: utf-8 -*-
"""
题库版本管理
=====================
实现版本号管理、增量更新机制和更新检查功能
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from .data_sources import DataSource, DataSourceManager
from .question_model import Question


class VersionInfo:
    """版本信息"""

    def __init__(self, version: str, updated_at: str = None, question_count: int = 0):
        self.version = version
        self.updated_at = updated_at or get_current_timestamp()
        self.question_count = question_count

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "updated_at": self.updated_at,
            "question_count": self.question_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VersionInfo":
        return cls(
            version=data.get("version", "1.0"),
            updated_at=data.get("updated_at"),
            question_count=data.get("question_count", 0)
        )

    def __gt__(self, other: "VersionInfo") -> bool:
        return compare_versions(self.version, other.version) > 0

    def __lt__(self, other: "VersionInfo") -> bool:
        return compare_versions(self.version, other.version) < 0

    def __eq__(self, other: "VersionInfo") -> bool:
        return compare_versions(self.version, other.version) == 0

    def __ge__(self, other: "VersionInfo") -> bool:
        return compare_versions(self.version, other.version) >= 0

    def __le__(self, other: "VersionInfo") -> bool:
        return compare_versions(self.version, other.version) <= 0


class UpdateRecord:
    """更新记录"""

    def __init__(self, version: str, update_time: str, status: str, 
                 added: int = 0, updated: int = 0, removed: int = 0, 
                 error_message: str = ""):
        self.version = version
        self.update_time = update_time
        self.status = status
        self.added = added
        self.updated = updated
        self.removed = removed
        self.error_message = error_message

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "update_time": self.update_time,
            "status": self.status,
            "added": self.added,
            "updated": self.updated,
            "removed": self.removed,
            "error_message": self.error_message
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UpdateRecord":
        return cls(
            version=data.get("version", ""),
            update_time=data.get("update_time", ""),
            status=data.get("status", "unknown"),
            added=data.get("added", 0),
            updated=data.get("updated", 0),
            removed=data.get("removed", 0),
            error_message=data.get("error_message", "")
        )


class VersionManager:
    """版本管理器"""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app")
        else:
            self.data_dir = data_dir
        
        os.makedirs(self.data_dir, exist_ok=True)
        self.version_file = os.path.join(self.data_dir, "version_info.json")
        self.update_history_file = os.path.join(self.data_dir, "update_history.json")
        
        self._current_version = self._load_current_version()
        self._update_history = self._load_update_history()

    def _load_current_version(self) -> VersionInfo:
        """加载当前版本信息"""
        if os.path.exists(self.version_file):
            try:
                with open(self.version_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return VersionInfo.from_dict(data)
            except Exception:
                pass
        return VersionInfo("1.0")

    def _save_current_version(self) -> bool:
        """保存当前版本信息"""
        try:
            tmp_path = self.version_file + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(self._current_version.to_dict(), f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.version_file)
            return True
        except Exception:
            return False

    def _load_update_history(self) -> list:
        """加载更新历史"""
        if os.path.exists(self.update_history_file):
            try:
                with open(self.update_history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return [UpdateRecord.from_dict(item) for item in data]
            except Exception:
                pass
        return []

    def _save_update_history(self) -> bool:
        """保存更新历史"""
        try:
            tmp_path = self.update_history_file + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                data = [record.to_dict() for record in self._update_history]
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.update_history_file)
            return True
        except Exception:
            return False

    def get_current_version(self) -> VersionInfo:
        """获取当前版本"""
        return self._current_version

    def set_current_version(self, version: str, question_count: int = 0) -> bool:
        """设置当前版本"""
        self._current_version = VersionInfo(version, get_current_timestamp(), question_count)
        return self._save_current_version()

    def check_for_update(self, source: DataSource) -> Optional[VersionInfo]:
        """检查是否有更新"""
        try:
            remote_version = VersionInfo(source.get_version())
            if remote_version > self._current_version:
                return remote_version
        except Exception:
            pass
        return None

    def perform_update(self, ds_manager: DataSourceManager) -> UpdateRecord:
        """执行更新"""
        update_time = get_current_timestamp()
        added = 0
        updated = 0
        removed = 0
        error_message = ""
        
        try:
            for source in ds_manager.get_all_sources():
                if source.get_name() == "main":
                    continue
                
                remote_version = source.get_version()
                if not remote_version:
                    continue
                
                if not source.update():
                    continue
                
                questions = source.get_questions()
                for q in questions:
                    if q.version and q.version > self._current_version.version:
                        added += 1
            
            new_version = ds_manager.get_version()
            self._current_version = VersionInfo(new_version, update_time, 
                                               ds_manager.get_total_question_count())
            self._save_current_version()
            
            record = UpdateRecord(
                version=new_version,
                update_time=update_time,
                status="success",
                added=added,
                updated=updated,
                removed=removed
            )
            self._update_history.insert(0, record)
            if len(self._update_history) > 50:
                self._update_history = self._update_history[:50]
            self._save_update_history()
            
            return record
            
        except Exception as e:
            error_message = str(e)
            record = UpdateRecord(
                version=self._current_version.version,
                update_time=update_time,
                status="failed",
                added=0,
                updated=0,
                removed=0,
                error_message=error_message
            )
            self._update_history.insert(0, record)
            self._save_update_history()
            return record

    def get_update_history(self, limit: int = 10) -> list:
        """获取更新历史"""
        return self._update_history[:limit]

    def get_last_update_time(self) -> Optional[str]:
        """获取上次更新时间"""
        if self._update_history:
            return self._update_history[0].update_time
        return None

    def is_update_needed(self, source: DataSource) -> bool:
        """判断是否需要更新"""
        return self.check_for_update(source) is not None

    def get_update_status(self) -> Dict[str, Any]:
        """获取更新状态"""
        last_update = self.get_last_update_time()
        return {
            "current_version": self._current_version.version,
            "current_version_updated_at": self._current_version.updated_at,
            "question_count": self._current_version.question_count,
            "last_update_time": last_update,
            "update_history_count": len(self._update_history)
        }


def compare_versions(v1: str, v2: str) -> int:
    """比较两个版本号"""
    parts1 = [int(p) if p.isdigit() else p for p in v1.split('.')]
    parts2 = [int(p) if p.isdigit() else p for p in v2.split('.')]
    
    max_len = max(len(parts1), len(parts2))
    parts1 += [0] * (max_len - len(parts1))
    parts2 += [0] * (max_len - len(parts2))
    
    for p1, p2 in zip(parts1, parts2):
        if p1 > p2:
            return 1
        elif p1 < p2:
            return -1
    return 0


def get_current_timestamp() -> str:
    """获取当前时间戳字符串"""
    return datetime.now().isoformat()


__all__ = [
    "VersionInfo",
    "UpdateRecord",
    "VersionManager",
    "compare_versions",
    "get_current_timestamp"
]
