# -*- coding: utf-8 -*-
"""
客户数据 API
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.services import PlatformService
from backend.utils.crypto import decrypt
from backend.utils import norm

router = APIRouter(prefix="/api", tags=["customers"])


def norm_customer(item: dict) -> dict:
    """规范化客户数据"""
    r = dict(item)
    for fld in ("customerName", "customerPhone", "customerEmail", "idCard"):
        v = r.get(fld)
        if v is not None:
            r[fld] = str(v)
            r[fld + "Decrypted"] = decrypt(str(v))

    return norm(r)


@router.get("/customers")
async def api_customers():
    """获取全量客户数据"""
    try:
        token = PlatformService.get_token()
        customers = PlatformService.fetch_paged(
            token,
            "/app-api/robot/user-family/customer-page",
            normalizer=norm_customer,
            label="客户",
        )

        return JSONResponse({
            "customers": customers,
            "total": len(customers)
        })

    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "customers": []
        }, status_code=500)
