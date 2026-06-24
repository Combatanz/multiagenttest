# -*- coding: utf-8 -*-
"""
问诊 Agent 的技能函数
"""
from typing import Dict, List, Optional

from backend.services import OllamaService
from backend.utils import extract_info
from config.settings import REQUIRED_FIELDS

from .prompts import get_agent_system_prompt, get_report_prompt


def chat_with_user(
    user_input: str,
    collected: Dict[str, str],
    history: List[Dict[str, str]],
) -> str:
    """
    与用户进行多轮对话
    返回 AI 回复
    """
    # 抽取用户输入中的信息
    extract_info(user_input, collected)

    # 构建系统提示
    sys_prompt = get_agent_system_prompt(collected)

    # 构建消息列表
    messages = [{"role": "system", "content": sys_prompt}]

    # 加入历史记录（保留最近6轮）
    for m in history[-6:]:
        messages.append(m)

    # 加入当前用户输入
    messages.append({"role": "user", "content": user_input})

    # 调用模型
    return OllamaService.quick_chat(messages)


def generate_report(
    collected: Dict[str, str],
    image_b64: Optional[str] = None,
) -> str:
    """
    根据收集的信息生成报告
    返回完整报告文本
    """
    has_image = image_b64 is not None

    # 构建系统提示
    sys_msg = get_report_prompt(collected, has_image=has_image)

    # 构建消息列表
    messages = [{"role": "system", "content": sys_msg}]

    if has_image:
        messages.append({
            "role": "user",
            "content": "请根据问诊信息和图像生成完整报告。",
            "_has_image": True,
        })
    else:
        messages.append({
            "role": "user",
            "content": "请根据问诊信息生成完整报告。",
        })

    # 调用模型生成报告
    return OllamaService.chat(messages, image_b64=image_b64)


def should_generate_report(
    collected: Dict[str, str],
    image_b64: Optional[str] = None,
    force: bool = False,
) -> bool:
    """
    判断是否应该生成报告
    """
    if force:
        return True

    filled = len(collected)
    # 有图像且至少4个字段，或至少6个字段
    return (image_b64 is not None and filled >= 4) or filled >= 6


def get_next_question_hint(collected: Dict[str, str]) -> str:
    """
    返回接下来应该问的问题提示
    """
    remaining = [f for f in REQUIRED_FIELDS if f not in collected]
    if remaining:
        return f"还需要了解：{', '.join(remaining[:3])}"
    return "信息已足够，可以生成报告了"
