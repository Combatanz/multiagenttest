# -*- coding: utf-8 -*-
"""
通用辅助函数
"""
import json
import re
from typing import Any, Optional


def safe_json(v: Any, default=None) -> Any:
    """安全的 JSON 解析"""
    if default is None:
        default = {}
    if isinstance(v, (dict, list)):
        return v
    if not v:
        return default
    try:
        return json.loads(v)
    except Exception:
        return default


def maybe_num(v: Any) -> Any:
    """尝试将字符串转为数字"""
    if isinstance(v, str):
        s = v.strip()
        try:
            return int(s) if s.lstrip("-").isdigit() else float(s)
        except ValueError:
            return v
    return v


def norm(obj: Any) -> Any:
    """递归规范化对象中的所有值"""
    if isinstance(obj, dict):
        return {k: norm(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [norm(i) for i in obj]
    return maybe_num(obj)


def fmt_val(v: Any) -> str:
    """格式化数值为字符串"""
    if v is None:
        return "—"
    try:
        return f"{float(v):.4f}"
    except Exception:
        return str(v)


def mask_phone(p: Any) -> str:
    """手机号脱敏"""
    p = str(p) if p is not None else ""
    return f"{p[:3]}****{p[-4:]}" if len(p) >= 7 else (p or "—")


def extract_info(text: str, collected: dict) -> None:
    """从用户输入中抽取关键健康信息"""
    patterns = {
        "主要反馈": r"(头[晕痛]|失眠|乏力|心悸|胸闷|腹[胀痛]|腰[酸痛]|手脚[冰凉冷]|[出盗]汗|口[干苦渴]|便[秘溏]|皮肤[痒过敏]|[怕冷热])",
        "持续时间": r"((持续|已经|大概|大约|差不多|最近|近来)?\d+\s*(天|周|月|年|小时)|一[两二]天|一[两二]周|半个月|很久|长期|最近)",
        "过往健康情况": r"(以前|之前|过往|平时|一直|长期|体质|基础|家族|没有.*问题|无.*问题)",
        "睡眠状况": r"(失眠|睡眠[差好浅深]|多梦|早醒|入睡困难|睡\d+小时)",
        "情绪状态": r"(焦虑|抑郁|烦躁|情绪[低落差波动]|压力[大小]|[容易]发[脾气怒]|心情不好)",
        "饮食习惯": r"(口味[偏重淡甜苦辣]|[爱好喜]吃[甜辣冷热生]|食欲[差好正常]|消化[差好]|容易胀气)",
    }

    for field_name, pattern in patterns.items():
        if field_name not in collected:
            m = re.search(pattern, text)
            if m:
                collected[field_name] = m.group()
