# -*- coding: utf-8 -*-
"""
报告查询 API
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from backend.services import PlatformService
from backend.utils.crypto import decrypt
from backend.utils import norm
from config.settings import _REPORT_ENDPOINT

router = APIRouter(prefix="/api", tags=["reports"])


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


@router.get("/reports")
async def api_reports():
    """获取全量报告"""
    try:
        token = PlatformService.get_token()
        reports = PlatformService.fetch_paged(
            token,
            _REPORT_ENDPOINT,
            normalizer=norm_report,
            label="报告",
        )

        return JSONResponse({
            "reports": reports,
            "total": len(reports)
        })

    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "reports": []
        }, status_code=500)
