# -*- coding: utf-8 -*-
"""
问诊 Agent Skills 包初始化
"""
from .prompts import (
    get_agent_system_prompt,
    get_report_prompt,
    load_system_prompt,
)
from .skills import (
    chat_with_user,
    generate_report,
    get_next_question_hint,
    should_generate_report,
)

__all__ = [
    "load_system_prompt",
    "get_agent_system_prompt",
    "get_report_prompt",
    "chat_with_user",
    "generate_report",
    "should_generate_report",
    "get_next_question_hint",
]
