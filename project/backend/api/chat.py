# -*- coding: utf-8 -*-
"""
聊天代理 API（Ollama 转发）
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from backend.services import OllamaService
from config.settings import MODELS, OLLAMA_URL

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
async def proxy_chat(request: Request):
    """
    代理 Ollama 请求，解决浏览器跨域问题
    前端把 Ollama 请求发到这里，由服务端转发给本地 Ollama。
    """
    body = await request.json()
    requested_role = body.pop("model_role", None) or body.pop("target_role", None)
    requested_model = body.pop("target_model", None)
    body["stream"] = False  # 强制非流式

    messages = body.get("messages") or []
    messages.append({
        "role": "system",
        "content": (
            "最高优先级要求：本系统只做体质检测和日常调理建议，不是医疗服务。"
            "回复中不要出现诊断、治疗、病因、疾病、检查、医院、处方、药物、就医、患者、医生等医疗化词语。"
            "将症状改为身体反馈，将问诊改为问答，将四诊报告改为体质状态与调理建议。"
            "最终内容应包含体质辨别、饮食推荐、按摩点与艾灸点、推荐产品。"
        ),
    })
    body["messages"] = messages
    has_image = any(m.get("images") for m in messages if isinstance(m, dict))
    model_key = None
    if requested_role in MODELS:
        model_key = requested_role
        body["model"] = MODELS[requested_role]["name"]
    elif requested_model:
        body["model"] = str(requested_model)
        for key, config in MODELS.items():
            if config.get("name") == body["model"]:
                model_key = key
                break
    else:
        model_key = "vision" if has_image else "inquiry"
        body["model"] = MODELS[model_key]["name"]

    model_name = body["model"]
    if model_key is None:
        model_key = "vision" if "vl" in model_name.lower() else "inquiry"
    model_config = MODELS.get(model_key, MODELS["inquiry"])
    options = body.setdefault("options", {})
    options.setdefault("temperature", model_config["temperature"])
    options["num_predict"] = max(
        int(options.get("num_predict") or 0),
        int(model_config["max_tokens"]),
    )
    options.setdefault("num_ctx", 8192)

    try:
        # 使用 requests 直接调用 Ollama
        import requests
        print(f"[chat] 调用 Ollama model={body.get('model')}", flush=True)
        resp = await run_in_threadpool(
            requests.post,
            OLLAMA_URL,
            json=body,
            timeout=600,
            headers={"Content-Type": "application/json"},
        )
        resp.raise_for_status()
        data = resp.json()

        # 剥离思考块
        msg = data.get("message", {})
        raw_content = msg.get("content", "") or ""
        import re
        clean = re.sub(
            r"<think>.*?</think>",
            "",
            raw_content,
            flags=re.DOTALL
        ).strip()

        if clean.lstrip().startswith("<think>") and "</think>" not in clean:
            clean = ""

        if clean != raw_content:
            data["message"]["content"] = _sanitize_sensitive_terms(clean) if clean else (
                "❌ 模型只返回了思考内容，没有生成可展示回复。请重试。"
            )
        else:
            data["message"]["content"] = _sanitize_sensitive_terms(raw_content)

        return JSONResponse(content=data)

    except Exception as e:
        import requests
        if isinstance(e, requests.exceptions.ConnectionError):
            return JSONResponse(
                {"error": "无法连接 Ollama\n请确认：1. 运行 ollama serve  2. 运行 ollama run qwen3-vl:8b"},
                status_code=502,
            )
        elif isinstance(e, requests.exceptions.Timeout):
            return JSONResponse(
                {"error": "Ollama 响应超时（超过600秒），请稍后重试"},
                status_code=504,
            )
        else:
            return JSONResponse(
                {"error": f"代理错误：{str(e)}"},
                status_code=502
            )


def _sanitize_sensitive_terms(text: str) -> str:
    """把医疗化措辞替换成体质管理表达。"""
    replacements = {
        "## 1. 整体情况": "## 1. 身体状态概览",
        "## 2. 舌象/面象分析": "## 2. 舌面观察与问答要点",
        "## 3. 体质特征": "## 3. 体质辨别",
        "## 5. 日常建议": "## 5. 饮食推荐",
        "## 6. 体质类型": "## 6. 按摩点与艾灸点",
        "中医四诊报告": "体质状态与调理建议",
        "四诊分析报告": "体质状态分析",
        "四诊报告": "体质建议",
        "四诊": "体质观察",
        "问诊": "问答",
        "主诉症状": "主要反馈",
        "病程时长": "持续时间",
        "既往病史": "过往健康情况",
        "诊断": "体质判断",
        "治疗": "调理",
        "病因": "可能影响因素",
        "疾病": "健康困扰",
        "症状": "身体反馈",
        "医院": "线下专业机构",
        "就医": "寻求线下专业人士帮助",
        "检查": "了解",
        "处方": "方案",
        "药物": "调理品",
        "患者": "用户",
        "医生": "专业人士",
        "医疗": "体质管理",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text
