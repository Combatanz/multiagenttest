# -*- coding: utf-8 -*-
"""
会话状态模型
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any


class AgentState:
    """Agent 会话状态常量"""
    IDLE = "idle"
    COLLECTING = "collecting"
    ANALYZING = "analyzing"
    REPORT = "report"


@dataclass
class InquirySession:
    """问诊会话"""
    phone: str = ""
    state: str = field(default_factory=lambda: AgentState.COLLECTING)
    collected: Dict[str, str] = field(default_factory=dict)
    history: List[Dict[str, str]] = field(default_factory=list)
    image_b64: Optional[str] = None
    image_hash: str = ""
    vision_report: Dict[str, Any] = field(default_factory=dict)
    vision_raw_response: str = ""
    inquiry_result: Dict[str, str] = field(default_factory=dict)
    workflow_trace: List[Dict[str, Any]] = field(default_factory=list)
    turn: int = 0
    final_report: str = ""

    @property
    def is_ready(self) -> bool:
        """判断是否收集足够信息"""
        filled = len(self.collected)
        return (self.image_b64 is not None and filled >= 4) or filled >= 6
