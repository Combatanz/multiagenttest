# -*- coding: utf-8 -*-
"""
API 包初始化
"""
from fastapi import APIRouter

# 导入各个 API 模块
from . import chat, customers, health, memory, pulse, reports, tongue

# 创建总路由
api_router = APIRouter()

# 注册各模块路由
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(pulse.router)
api_router.include_router(reports.router)
api_router.include_router(customers.router)
api_router.include_router(memory.router)
api_router.include_router(tongue.router)

__all__ = ["api_router"]
