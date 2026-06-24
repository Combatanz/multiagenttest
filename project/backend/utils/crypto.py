# -*- coding: utf-8 -*-
"""
AES 解密工具
"""
import base64

from config.settings import AES_KEY_B64

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad

    _AES_KEY = base64.b64decode(AES_KEY_B64)

    def decrypt(s: str) -> str:
        """AES ECB 解密"""
        if not s:
            return s
        try:
            raw = AES.new(_AES_KEY, AES.MODE_ECB).decrypt(bytes.fromhex(s))
            return unpad(raw, AES.block_size).decode("utf-8")
        except Exception:
            return s

except ImportError:
    def decrypt(s: str) -> str:
        """AES 未安装，原样返回"""
        return s
