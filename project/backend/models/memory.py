# -*- coding: utf-8 -*-
"""
记忆存储模型
"""
import json
from pathlib import Path
from typing import Dict, List, Optional

from backend.utils import now_str


class MemoryStore:
    """本地 JSON 记忆存储"""

    def __init__(self, path: str = "tcm_memory.json"):
        self.path = Path(path)
        self._data: dict = self._load()

    def _load(self) -> dict:
        """加载存储文件"""
        if self.path.exists():
            try:
                return json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"users": {}, "sessions": []}

    def save(self) -> None:
        """保存到磁盘"""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def get_user(self, phone: str) -> dict:
        """获取用户记录"""
        return self._data["users"].get(phone, {})

    def update_user(self, phone: str, data: dict) -> None:
        """更新用户数据"""
        u = self._data["users"].setdefault(phone, {})
        u.update(data)
        u["last_seen"] = now_str()
        self.save()

    def save_report_summary(self, phone: str, summary: dict) -> None:
        """保存报告摘要"""
        u = self._data["users"].setdefault(phone, {})
        history = u.setdefault("report_history", [])
        history.append({**summary, "time": now_str()})
        if len(history) > 20:
            history[:] = history[-20:]
        self.save()

    def get_history_text(self, phone: str) -> str:
        """获取用户历史文本"""
        u = self.get_user(phone)
        if not u:
            return "（无历史记录）"

        lines = []
        if u.get("constitution"):
            lines.append(f"历史体质：{u['constitution']}")

        if u.get("report_history"):
            last = u["report_history"][-1]
            lines.append(
                f"上次就诊：{last.get('time', '—')} | "
                f"体质：{last.get('constitution', '—')}"
            )

        return "\n".join(lines) if lines else "（首次就诊）"
