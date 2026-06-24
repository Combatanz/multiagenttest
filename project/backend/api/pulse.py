# -*- coding: utf-8 -*-
"""
脉诊查询 API
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.services import PlatformService
from backend.utils import mask_phone, norm, now_str
from backend.utils.crypto import decrypt
from config.settings import _REPORT_ENDPOINT

router = APIRouter(prefix="/api", tags=["pulse"])


def norm_report(item: dict) -> dict:
    """规范化报告数据"""
    r = dict(item)
    for fld in ("customerName", "customerPhone", "customerEmail", "idCard"):
        v = r.get(fld)
        if v is not None:
            r[fld] = str(v)
            r[fld + "Decrypted"] = decrypt(str(v))

    if "reportId" not in r and "repoetId" in r:
        r["reportId"] = r.get("repoetId")

    return norm(r)


@router.get("/pulse")
async def api_pulse(phone: str = ""):
    """根据手机号查询脉诊报告"""
    phone = phone.strip()
    if not phone:
        return JSONResponse({
            "error": "请输入手机号",
            "reports": []
        })

    try:
        token = PlatformService.get_token()
        reports = PlatformService.fetch_paged(
            token,
            _REPORT_ENDPOINT,
            filters={"customerPhone": phone},
            normalizer=norm_report,
            label="脉诊报告",
        )

        return JSONResponse({
            "status": f"✅ {mask_phone(phone)} | 共 {len(reports)} 份 | {now_str()}",
            "reports": reports,
        })

    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "reports": []
        }, status_code=500)
