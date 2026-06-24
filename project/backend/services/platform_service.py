# -*- coding: utf-8 -*-
"""
平台 API 调用服务
"""
import hashlib
import time
from typing import Callable, Dict, List, Optional

import requests

from backend.utils import bj_ts
from config.settings import (
    APP_KEY,
    APP_SECRET_ZF,
    PLATFORM_BASE,
    PLATFORM_PAGE,
    TIMEOUT,
    _REPORT_ENDPOINT,
    _REPORT_END,
    _REPORT_START,
    _ZF_HEADERS,
)


class PlatformService:
    """第三方平台 API 服务"""

    @staticmethod
    def get_token() -> str:
        """获取平台访问令牌"""
        ts = bj_ts()
        sign = hashlib.md5(
            f"{ts}{APP_SECRET_ZF}".encode()
        ).hexdigest().upper()

        session = requests.Session()
        session.headers.update(_ZF_HEADERS)
        session.trust_env = False

        resp = session.post(
            f"{PLATFORM_BASE}/app-api/system/oauth2/partner-get-token",
            json={"timestamp": ts, "sign": sign, "appkey": APP_KEY},
            timeout=15,
            verify=False,
        )
        resp.raise_for_status()
        body = resp.json()

        if str(body.get("code")) != "0":
            raise RuntimeError(f"Token 获取失败：{body}")

        return body["data"]["accessToken"]

    @staticmethod
    def fetch_paged(
        token: str,
        endpoint: str,
        filters: Optional[Dict] = None,
        normalizer: Optional[Callable] = None,
        label: str = "数据",
        max_retry: int = 3,
    ) -> List:
        """分页获取数据"""
        url = f"{PLATFORM_BASE}{endpoint}"
        headers = {**_ZF_HEADERS, "Authorization": token}
        ef = dict(filters or {})

        if endpoint == _REPORT_ENDPOINT:
            ef.setdefault("startTime", _REPORT_START)
            ef.setdefault("endTime", _REPORT_END)

        page, total, results = 1, None, []

        while True:
            payload = {"pageNo": page, "pageSize": PLATFORM_PAGE}
            for k, v in ef.items():
                if v not in (None, "", []):
                    payload[k] = v

            body, last_err = None, None
            session = requests.Session()
            session.headers.update(_ZF_HEADERS)
            session.trust_env = False

            for attempt in range(1, max_retry + 1):
                try:
                    resp = session.post(
                        url,
                        json=payload,
                        headers=headers,
                        timeout=TIMEOUT,
                        verify=False,
                    )
                    resp.raise_for_status()
                    body = resp.json()
                    break
                except Exception as e:
                    last_err = e
                    if attempt < max_retry:
                        time.sleep(2 * attempt)

            if body is None:
                raise RuntimeError(f"{label}第{page}页失败：{last_err}")

            if str(body.get("code")) != "0":
                raise RuntimeError(f"{label}查询失败：{body}")

            data = body.get("data") or {}
            items = data.get("list") or []

            if total is None:
                total = int(data.get("total") or 0)

            for item in items:
                results.append(normalizer(item) if normalizer else item)

            if (page - 1) * PLATFORM_PAGE + len(items) >= (total or 0) or not items:
                break

            page += 1

        return results
