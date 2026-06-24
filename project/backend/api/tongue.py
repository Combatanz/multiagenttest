# -*- coding: utf-8 -*-
"""
舌面测试 API
处理摄像头拍摄的舌面图像并生成观察报告
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from agents import get_inquiry_agent

router = APIRouter(prefix="/api", tags=["tongue"])
agent = get_inquiry_agent()


@router.post("/tongue/analyze")
async def analyze_tongue(request: Request):
    """
    分析舌面图像并生成报告
    
    请求体:
    {
        "image_b64": "data:image/jpeg;base64,...",  # 或仅 base64 编码部分
        "mode": "simple" | "full"  # simple: 仅舌面观察, full: 综合报告
    }
    
    响应:
    {
        "status": "success" | "error",
        "report": "生成的报告(Markdown格式)",
        "error": "错误信息(如果失败)"
    }
    """
    try:
        body = await request.json()
        image_b64 = body.get("image_b64", "").strip()
        mode = body.get("mode", "simple")
        
        # 处理 data:image/... 格式
        if image_b64.startswith("data:image"):
            image_b64 = image_b64.split(",")[1] if "," in image_b64 else image_b64
        
        if not image_b64:
            return JSONResponse({
                "status": "error",
                "error": "没有提供图像数据",
                "report": ""
            }, status_code=400)
        
        print(
            f"[tongue] 收到舌面分析请求，图片base64长度={len(image_b64)}，开始调用 qwen3-vl:8b",
            flush=True,
        )

        # Vision Agent 分析舌面
        result = await run_in_threadpool(agent.vision_agent.analyze_tongue, image_b64)
        print(f"[tongue] qwen3-vl:8b 返回状态={result.get('status')}", flush=True)
        
        if result.get("status") != "success":
            error_msg = result.get("error", "未知错误")
            print(f"[tongue] 舌面分析失败：{error_msg}", flush=True)
            return JSONResponse({
                "status": "error",
                "error": f"舌面分析失败: {error_msg}",
                "report": ""
            }, status_code=500)
        
        diagnosis = result.get("diagnosis") or {}
        vision_payload = dict(diagnosis)
        if result.get("raw_response"):
            vision_payload["raw_response"] = result["raw_response"]
        
        # Synthesis Agent 生成报告
        print("[tongue] 开始调用 qwen3.5:9b 整理舌面报告", flush=True)
        report = await run_in_threadpool(
            agent.synthesis_agent.generate_report,
            {},
            vision_payload,
            [],
        )
        print(f"[tongue] qwen3.5:9b 报告长度={len(report or '')}", flush=True)
        
        if not report or report.strip() == "":
            return JSONResponse({
                "status": "error",
                "error": "报告生成失败",
                "report": ""
            }, status_code=500)
        
        return JSONResponse({
            "status": "success",
            "report": f"## ✅ 舌面观察报告\n\n{report}",
            "error": ""
        })
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        return JSONResponse({
            "status": "error",
            "error": f"服务器错误: {str(e)}",
            "report": "",
            "debug": error_detail
        }, status_code=500)
