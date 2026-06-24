# -*- coding: utf-8 -*-
"""
记忆查询 API
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.services import MemoryService

router = APIRouter(prefix="/api", tags=["memory"])


@router.get("/memory")
async def api_memory(phone: str = ""):
    """查询用户记忆"""
    phone = phone.strip()
    if not phone:
        return JSONResponse({"text": "（未绑定手机号）"})

    text = MemoryService.get_history(phone)
    return JSONResponse({"text": text})
