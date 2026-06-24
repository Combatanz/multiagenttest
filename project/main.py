# -*- coding: utf-8 -*-
"""
蔡文姬 · 中医四诊仪 · 主启动程序
═══════════════════════════════════════════════

架构：
  ├─ FastAPI 主应用  → iPad 前端 + API 路由
  ├─ Gradio 后台     → 管理界面
  └─ Agent 系统      → 问诊 Agent

启动：python main.py
访问：http://localhost:8000       ← iPad 前端
      http://localhost:8000/gradio  ← Gradio 管理后台
═══════════════════════════════════════════════
"""
import os
import sys
import shutil
import socket
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT.parent))

# 启动时强制清除所有 Gradio 缓存，确保加载最新的UI
print("\n⏳ 启动系统，清除所有缓存...")

# 清除多个可能的Gradio缓存位置
cache_locations = [
    Path.home() / ".gradio_cached_examples",
    Path.home() / ".cache" / "gradio",
    Path.home() / ".gradio",
    PROJECT_ROOT / ".gradio",
    PROJECT_ROOT / "__pycache__",
]

cache_count = 0
for cache_path in cache_locations:
    if cache_path.exists():
        try:
            if cache_path.is_dir():
                shutil.rmtree(cache_path)
            else:
                cache_path.unlink()
            print(f"  ✓ 已清除: {cache_path}")
            cache_count += 1
        except Exception as e:
            print(f"  ⚠ 无法清除 {cache_path}: {e}")

print(f"  ✓ 总共清除 {cache_count} 个缓存位置")

# 清除Python的bytecode缓存
import py_compile
py_compile.PycFileRemovedError = None  # 防止错误
print("  ✓ Python bytecode 缓存已清理")

# 设置环境变量
os.environ["NO_PROXY"] = "localhost,127.0.0.1,::1,open.bitmoji-zm.com"
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"  # 禁用Gradio分析
os.environ["GRADIO_THEME"] = "default"  # 强制使用default主题

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
import gradio as gr
import uvicorn

from backend.api import api_router
from frontend import UI_CSS, get_cached_html, create_gradio_ui
from config.settings import API_TITLE, API_VERSION

print("\n" + "="*60)
print("🚀 蔡文姬 · 中医四诊仪 启动中...")
print("="*60)
app = FastAPI(title=API_TITLE, version=API_VERSION)

# 添加跨域中间件（iPad Safari 需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加禁用缓存中间件 - 确保Gradio UI总是最新
@app.middleware("http")
async def disable_cache_middleware(request, call_next):
    response = await call_next(request)
    # 对所有路径添加缓存禁用头，特别是 /gradio 路径
    if "/gradio" in request.url.path or request.url.path.endswith((".js", ".css")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

# ============================================================
# API 路由
# ============================================================
app.include_router(api_router)

# ============================================================
# 根路径：返回 iPad HTML 前端
# ============================================================
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """返回内嵌的 iPad 三屏前端页面（无需外部文件）"""
    html_content = get_cached_html()
    return Response(
        content=html_content.encode("utf-8"),
        media_type="text/html; charset=utf-8",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
        },
    )

# ============================================================
# Gradio 管理后台
# ============================================================
print("\n✓ 正在挂载 Gradio 管理后台...")
gradio_interface = create_gradio_ui()
app = gr.mount_gradio_app(app, gradio_interface, path="/gradio", css=UI_CSS)
print("✓ Gradio 管理后台已挂载")


def find_available_port(start_port: int = 8000, max_tries: int = 20) -> int:
    """返回可用端口。默认优先使用 8000，被占用时递增查找。"""
    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    raise RuntimeError(f"端口 {start_port}-{start_port + max_tries - 1} 均被占用，请先关闭旧服务。")

# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    preferred_port = int(os.getenv("APP_PORT", "8000"))
    app_port = find_available_port(preferred_port)
    if app_port != preferred_port:
        print(f"⚠ 端口 {preferred_port} 已被占用，自动改用 {app_port}")

    print(f"""
╔════════════════════════════════════════════════════════╗
║       蔡文姬 · 中医四诊仪 - 体质检测系统               ║
╠════════════════════════════════════════════════════════╣
║                                                        ║
║  ✅ 首页布局已更新：2×2 田字格 + 长条形设备观测        ║
║                                                        ║
║  🌐 iPad 前端：http://localhost:{app_port:<5}/             ║
║  📱 Gradio 管理后台：http://localhost:{app_port:<5}/gradio ║
║  🌐 通过 Tunnel：Cloudflare Tunnel                     ║
║                                                        ║
║  按 Ctrl+C 停止服务                                    ║
║                                                        ║
╚════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=app_port,
        log_level="info",
    )
