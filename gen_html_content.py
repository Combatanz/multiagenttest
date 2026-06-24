# 生成前端 HTML content 文件
with open('html_b64.txt', 'r', encoding='utf-8') as f:
    b64_content = f.read().strip()

code = '''# -*- coding: utf-8 -*-
"""
前端 HTML 内容

iPad 三屏前端，使用 base64 编码内嵌以避免编码问题
"""
import base64

_HTML_B64 = "''' + b64_content + '''"


def get_html_content() -> str:
    """解码并返回 HTML 内容"""
    try:
        return base64.b64decode(_HTML_B64).decode("utf-8")
    except Exception as e:
        return f"<html><body>HTML 加载失败：{e}</body></html>"


# 缓存解码后的 HTML
_cached_html = None


def get_cached_html() -> str:
    """获取缓存的 HTML 内容"""
    global _cached_html
    if _cached_html is None:
        _cached_html = get_html_content()
    return _cached_html
'''

with open('project/frontend/html_content.py', 'w', encoding='utf-8') as f:
    f.write(code)

print(f"✅ HTML content 文件已创建 ({len(code)} 字符)")
print(f"✅ base64 长度：{len(b64_content)}")
