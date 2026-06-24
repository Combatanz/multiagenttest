# -*- coding: utf-8 -*-
"""
健康检查 API
"""
import requests
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from config.settings import OLLAMA_MODEL, OLLAMA_URL

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/ping")
async def ping():
    """存活检测"""
    return {"status": "ok", "service": "蔡文姬四诊仪", "html_embedded": True}


@router.get("/chat/test")
async def test_ollama():
    """检测 Ollama 是否在线"""
    try:
        r = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
        r.raise_for_status()
        data = r.json()
        models = [m["name"] for m in data.get("models", [])]
        target_ok = any(OLLAMA_MODEL.split(":")[0] in m for m in models)

        return JSONResponse({
            "ok": True,
            "models": models,
            "target_model": OLLAMA_MODEL,
            "target_loaded": target_ok,
            "message": f"Ollama 在线，已有模型：{', '.join(models) or '（无）'}",
        })

    except requests.exceptions.ConnectionError:
        return JSONResponse({
            "ok": False,
            "message": "Ollama 未启动，请运行：ollama serve",
        }, status_code=503)

    except Exception as e:
        return JSONResponse({
            "ok": False,
            "message": str(e),
        }, status_code=503)
