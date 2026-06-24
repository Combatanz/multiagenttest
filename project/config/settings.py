# -*- coding: utf-8 -*-
"""
蔡文姬 · 中医四诊仪 · 配置管理
"""
import os
from datetime import timedelta, timezone
from pathlib import Path

# ============================================================
# Ollama 模型配置（多模型支持）
# ============================================================
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_TIMEOUT = 600  # 生成报告耗时较长

# 各个 Agent 的模型配置
MODELS = {
    "vision": {
        "name": "qwen3-vl:8b",
        "timeout": 300,
        "temperature": 0.3,
        "max_tokens": 1024,
        "description": "舌面诊断专用模型（视觉识别能力强）"
    },
    "inquiry": {
        "name": "deepseek-r1:14b",
        "timeout": 300,
        "temperature": 0.4,
        "max_tokens": 1024,
        "description": "问诊对话专用模型（推理能力强）"
    },
    "synthesis": {
        "name": "qwen3.5:9b",
        "timeout": 300,
        "temperature": 0.3,
        "max_tokens": 2048,
        "description": "报告整合专用模型（文本处理快）"
    }
}

# 默认模型（向后兼容）
OLLAMA_MODEL = MODELS["inquiry"]["name"]

# ============================================================
# 文件与存储配置
# ============================================================
PROJECT_ROOT = Path(__file__).parent.parent.parent
MEMORY_FILE = PROJECT_ROOT / "data" / "tcm_memory.json"
PROMPT_DIR = PROJECT_ROOT / "prompts"

# ============================================================
# 体质-产品对应表
# ============================================================
CONSTITUTION_PRODUCT_MAP = {
    "气郁质": {
        "oil": "洋甘菊精油",
        "tea": "玫瑰桑葚茶",
        "color": "#7F77DD",
        "mech": "肝失疏泄"
    },
    "血瘀质": {
        "oil": "洋甘菊精油",
        "tea": "玫瑰桑葚茶",
        "color": "#D4537E",
        "mech": "气滞血瘀"
    },
    "特禀质": {
        "oil": "洋甘菊精油",
        "tea": "玫瑰桑葚茶",
        "color": "#EF9F27",
        "mech": "肝风内动/血虚风燥"
    },
    "阴虚质": {
        "oil": "茉莉精油",
        "tea": "银花决明茶",
        "color": "#E24B4A",
        "mech": "阴虚火旺"
    },
    "湿热质": {
        "oil": "茉莉精油",
        "tea": "银花决明茶",
        "color": "#BA7517",
        "mech": "湿热蕴结"
    },
    "阳虚质": {
        "oil": "生姜精油",
        "tea": "刺梨养胃茶",
        "color": "#185FA5",
        "mech": "脾肾阳气虚衰"
    },
    "气虚质": {
        "oil": "檀香精油",
        "tea": "人参玫瑰茯苓茶",
        "color": "#1D9E75",
        "mech": "脾肺气虚"
    },
    "痰湿质": {
        "oil": "檀香精油",
        "tea": "人参玫瑰茯苓茶",
        "color": "#639922",
        "mech": "脾虚生湿"
    },
    "平和质": {
        "oil": "檀香精油",
        "tea": "人参玫瑰茯苓茶",
        "color": "#888780",
        "mech": "气血调和"
    },
}

# ============================================================
# 问诊收集字段
# ============================================================
REQUIRED_FIELDS = [
    "主要反馈",
    "持续时间",
    "过往健康情况",
    "饮食习惯",
    "睡眠状况",
    "情绪状态",
]

# ============================================================
# 时间配置
# ============================================================
BJ_TZ = timezone(timedelta(hours=8))

# ============================================================
# 平台 API 配置
# ============================================================
PLATFORM_BASE = "https://api.shewenzhongyi.com"
APP_KEY = os.getenv("SHEWEN_APP_KEY", "")
APP_SECRET_ZF = os.getenv("SHEWEN_APP_SECRET_ZF", "")
PLATFORM_PAGE = 100
TIMEOUT = 45

_REPORT_START = "2020-01-01 00:00:00"
_REPORT_END = "2030-12-31 23:59:59"
_REPORT_ENDPOINT = "/app-api/constitution/new/brand-report-page"

_ZF_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Connection": "keep-alive",
}

# ============================================================
# AES 解密配置
# ============================================================
AES_KEY_B64 = os.getenv("SHEWEN_AES_KEY_B64", "")

# ============================================================
# HTTP 代理配置
# ============================================================
NO_PROXY = "localhost,127.0.0.1,::1,open.bitmoji-zm.com"

# ============================================================
# 模型参数
# ============================================================
OLLAMA_DEFAULT_TEMPERATURE = 0.3
OLLAMA_DEFAULT_MAX_TOKENS = 4096
OLLAMA_CHAT_TEMPERATURE = 0.4
OLLAMA_CHAT_MAX_TOKENS = 1024

# ============================================================
# FastAPI 配置
# ============================================================
API_TITLE = "蔡文姬四诊仪"
API_VERSION = "1.0.0"

# ============================================================
# Gradio 配置
# ============================================================
GRADIO_TITLE = "蔡文姬·管理后台"
