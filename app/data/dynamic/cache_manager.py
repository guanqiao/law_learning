# -*- coding: utf-8 -*-
"""
题库本地缓存管理
=====================
实现本地缓存策略，将远程数据缓存到本地文件
支持缓存失效机制和自动清理过期缓存
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from .question_model import Question, QuestionOption
from .data_sources import DataSource


class CacheEntry:
    """缓存条目"""

    def __init__(self, key: str, data: Any, expires_at: float, source: str = ""):
        self.key = key
        self.data = data
        self.expires_at = expires_at
        self.source = source
        self.created_at = time.time()

    def is_expired(self) -> bool:
        return time.time() > self.expires_at

    def get_ttl(self) -> float:
        return max(0, self.expires_at - time.time())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "key": self.key,
            "data": self.data,
            "expires_at": self.expires_at,
            "source": self.source,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CacheEntry":
        return cls(
            key=data.get("key", ""),
            data=data.get("data", {}),
            expires_at=data.get("expires_at", 0),
            source=data.get("source", "")
        )


class CacheManager:
    """缓存管理器"""

    DEFAULT_CACHE_TTL = 3600 * 24 * 7
    DEFAULT_MAX_CACHE_SIZE = 100 * 1024 * 1024
    CLEANUP_THRESHOLD = 0.8

    def __init__(self, cache_dir: str = None):
        if cache_dir is None:
            self.cache_dir = os.path.join(os.path.expanduser("~"), ".law_exam_app", "cache")
        else:
            self.cache_dir = cache_dir
        
        os.makedirs(self.cache_dir, exist_ok=True)
        self._cache: Dict[str, CacheEntry] = {}
        self._load_cache_index()

    def _get_cache_file_path(self, key: str) -> str:
        safe_key = key.replace("/", "_").replace("\\", "_").replace(":", "_")
        return os.path.join(self.cache_dir, f"{safe_key}.json")

    def _get_index_file_path(self) -> str:
        return os.path.join(self.cache_dir, "cache_index.json")

    def _load_cache_index(self):
        """加载缓存索引"""
        index_file = self._get_index_file_path()
        if os.path.exists(index_file):
            try:
                with open(index_file, 'r', encoding='utf-8') as f:
                    index_data = json.load(f)
                    for key, entry_data in index_data.items():
                        entry = CacheEntry.from_dict(entry_data)
                        if not entry.is_expired():
                            self._cache[key] = entry
            except Exception:
                self._cache = {}

    def _save_cache_index(self) -> bool:
        """保存缓存索引"""
        try:
            index_file = self._get_index_file_path()
            tmp_path = index_file + ".tmp"
            index_data = {key: entry.to_dict() for key, entry in self._cache.items()}
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(index_data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, index_file)
            return True
        except Exception:
            return False

    def _save_cache_data(self, key: str, data: Any) -> bool:
        """保存缓存数据"""
        try:
            cache_file = self._get_cache_file_path(key)
            tmp_path = cache_file + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, cache_file)
            return True
        except Exception:
            return False

    def _load_cache_data(self, key: str) -> Optional[Any]:
        """加载缓存数据"""
        cache_file = self._get_cache_file_path(key)
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return None

    def _cleanup_expired(self) -> int:
        """清理过期缓存"""
        expired_keys = [key for key, entry in self._cache.items() if entry.is_expired()]
        for key in expired_keys:
            self.delete(key)
        return len(expired_keys)

    def _cleanup_to_limit(self) -> int:
        """清理缓存到限制大小"""
        total_size = self._get_total_cache_size()
        if total_size < self.DEFAULT_MAX_CACHE_SIZE * self.CLEANUP_THRESHOLD:
            return 0

        entries_by_age = sorted(self._cache.values(), key=lambda e: e.created_at)
        cleaned = 0
        
        while total_size > self.DEFAULT_MAX_CACHE_SIZE * 0.5 and entries_by_age:
            entry = entries_by_age.pop(0)
            self.delete(entry.key)
            cleaned += 1
            total_size = self._get_total_cache_size()
        
        return cleaned

    def _get_total_cache_size(self) -> int:
        """获取总缓存大小"""
        total = 0
        for entry in self._cache.values():
            cache_file = self._get_cache_file_path(entry.key)
            if os.path.exists(cache_file):
                total += os.path.getsize(cache_file)
        return total

    def set(self, key: str, data: Any, ttl: int = None, source: str = "") -> bool:
        """设置缓存"""
        ttl = ttl or self.DEFAULT_CACHE_TTL
        expires_at = time.time() + ttl
        
        entry = CacheEntry(key, {"version": 1}, expires_at, source)
        self._cache[key] = entry
        
        if not self._save_cache_data(key, data):
            del self._cache[key]
            return False
        
        return self._save_cache_index()

    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        entry = self._cache.get(key)
        if not entry or entry.is_expired():
            if entry:
                self.delete(key)
            return None
        
        data = self._load_cache_data(key)
        if data is None:
            self.delete(key)
        return data

    def delete(self, key: str) -> bool:
        """删除缓存"""
        if key not in self._cache:
            return False
        
        cache_file = self._get_cache_file_path(key)
        if os.path.exists(cache_file):
            try:
                os.remove(cache_file)
            except Exception:
                pass
        
        del self._cache[key]
        return self._save_cache_index()

    def exists(self, key: str) -> bool:
        """检查缓存是否存在"""
        entry = self._cache.get(key)
        if not entry:
            return False
        if entry.is_expired():
            self.delete(key)
            return False
        return True

    def get_expires_at(self, key: str) -> Optional[float]:
        """获取缓存过期时间"""
        entry = self._cache.get(key)
        if entry and not entry.is_expired():
            return entry.expires_at
        return None

    def get_source(self, key: str) -> Optional[str]:
        """获取缓存来源"""
        entry = self._cache.get(key)
        if entry and not entry.is_expired():
            return entry.source
        return None

    def clear(self) -> bool:
        """清空所有缓存"""
        for key in list(self._cache.keys()):
            self.delete(key)
        return True

    def cleanup(self) -> Dict[str, int]:
        """执行缓存清理"""
        expired_count = self._cleanup_expired()
        limit_count = self._cleanup_to_limit()
        return {
            "expired_cleaned": expired_count,
            "limit_cleaned": limit_count,
            "remaining": len(self._cache)
        }

    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        total_size = self._get_total_cache_size()
        expired_count = sum(1 for entry in self._cache.values() if entry.is_expired())
        
        return {
            "total_entries": len(self._cache),
            "expired_entries": expired_count,
            "total_size_bytes": total_size,
            "total_size_mb": total_size / (1024 * 1024),
            "max_size_mb": self.DEFAULT_MAX_CACHE_SIZE / (1024 * 1024),
            "cache_dir": self.cache_dir
        }

    def get_keys(self) -> List[str]:
        """获取所有缓存键"""
        return list(self._cache.keys())


class QuestionCacheManager(CacheManager):
    """题目缓存管理器"""

    def __init__(self, cache_dir: str = None):
        super().__init__(cache_dir)
        self.questions_cache_key = "questions_all"
        self.subjects_cache_key = "subjects_list"

    def cache_questions(self, questions: List[Question], source: str = "", 
                        ttl: int = None) -> bool:
        """缓存题目列表"""
        data = [q.to_dict() for q in questions]
        key = f"{self.questions_cache_key}_{source}" if source else self.questions_cache_key
        return self.set(key, data, ttl, source)

    def get_cached_questions(self, source: str = "") -> Optional[List[Question]]:
        """获取缓存的题目列表"""
        key = f"{self.questions_cache_key}_{source}" if source else self.questions_cache_key
        data = self.get(key)
        if data is None:
            return None
        
        return [Question.from_dict(q_data) for q_data in data]

    def cache_subjects(self, subjects: List[str], ttl: int = None) -> bool:
        """缓存科目列表"""
        return self.set(self.subjects_cache_key, subjects, ttl)

    def get_cached_subjects(self) -> Optional[List[str]]:
        """获取缓存的科目列表"""
        return self.get(self.subjects_cache_key)

    def cache_source_questions(self, source_name: str, questions: List[Question], 
                               ttl: int = None) -> bool:
        """缓存指定数据源的题目"""
        return self.cache_questions(questions, source_name, ttl)

    def get_cached_source_questions(self, source_name: str) -> Optional[List[Question]]:
        """获取指定数据源的缓存题目"""
        return self.get_cached_questions(source_name)

    def invalidate_source_cache(self, source_name: str) -> bool:
        """使指定数据源的缓存失效"""
        key = f"{self.questions_cache_key}_{source_name}"
        return self.delete(key)

    def invalidate_all(self) -> bool:
        """使所有题目缓存失效"""
        keys_to_delete = [k for k in self.get_keys() 
                          if k.startswith(self.questions_cache_key) 
                          or k == self.subjects_cache_key]
        for key in keys_to_delete:
            self.delete(key)
        return True


def get_cache_key_for_source(source: DataSource) -> str:
    """获取数据源的缓存键"""
    return f"questions_{source.get_name()}"


__all__ = [
    "CacheEntry",
    "CacheManager",
    "QuestionCacheManager",
    "get_cache_key_for_source"
]
