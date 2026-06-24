# -*- coding: utf-8 -*-
"""
记忆存储服务
"""
from pathlib import Path

from backend.models.memory import MemoryStore
from config.settings import MEMORY_FILE


class MemoryService:
    """记忆存储管理"""

    _instance: MemoryStore = None

    @classmethod
    def get_instance(cls) -> MemoryStore:
        """获取单例"""
        if cls._instance is None:
            MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
            cls._instance = MemoryStore(str(MEMORY_FILE))
        return cls._instance

    @classmethod
    def get_user(cls, phone: str) -> dict:
        """获取用户记录"""
        return cls.get_instance().get_user(phone)

    @classmethod
    def update_user(cls, phone: str, data: dict) -> None:
        """更新用户数据"""
        cls.get_instance().update_user(phone, data)

    @classmethod
    def save_report(cls, phone: str, summary: dict) -> None:
        """保存报告"""
        cls.get_instance().save_report_summary(phone, summary)

    @classmethod
    def get_history(cls, phone: str) -> str:
        """获取历史文本"""
        return cls.get_instance().get_history_text(phone)
