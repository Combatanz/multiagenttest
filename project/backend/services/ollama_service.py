# -*- coding: utf-8 -*-
"""
Ollama 大语言模型调用服务
"""
import re
from typing import List, Optional

import requests

from config.settings import (
    MODELS,
    OLLAMA_CHAT_MAX_TOKENS,
    OLLAMA_CHAT_TEMPERATURE,
    OLLAMA_DEFAULT_MAX_TOKENS,
    OLLAMA_DEFAULT_TEMPERATURE,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
    OLLAMA_URL,
)


class OllamaService:
    """Ollama 模型服务"""

    @staticmethod
    def chat(
        messages: List[dict],
        image_b64: Optional[str] = None,
        temperature: float = OLLAMA_DEFAULT_TEMPERATURE,
        max_tokens: int = OLLAMA_DEFAULT_MAX_TOKENS,
        model: Optional[str] = None,
    ) -> str:
        """调用 Ollama 模型"""
        if model is None:
            model = OLLAMA_MODEL

        payload_msgs = []
        for m in messages:
            msg = {"role": m["role"], "content": m["content"]}
            if image_b64 and m.get("_has_image"):
                msg["images"] = [image_b64]
            payload_msgs.append(msg)

        try:
            resp = requests.post(
                OLLAMA_URL,
                json={
                    "model": model,
                    "messages": payload_msgs,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_ctx": 8192,
                        "num_predict": max_tokens,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                    },
                },
                timeout=OLLAMA_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
            raw = (data.get("message") or {}).get("content") or ""

            # 剥离 qwen3/deepseek-r1 的 <think>...</think> 思考块
            clean = re.sub(
                r"<think>[\s\S]*?</think>",
                "",
                raw,
                flags=re.DOTALL
            ).strip()

            # 如果剥离后为空但原始有内容，提取思考块之后的内容。
            # R1 在 max_tokens 太小时可能只输出思考块，不能再返回“正在整理”假象。
            if not clean and raw:
                after_think = re.sub(
                    r"^.*</think>",
                    "",
                    raw,
                    flags=re.DOTALL
                ).strip()
                clean = after_think

            if clean:
                if clean.lstrip().startswith("<think>") and "</think>" not in clean:
                    return (
                        "❌ 模型回复被截断在思考阶段，没有生成可展示回复。"
                        "请重试，或继续调大 deepseek-r1:14b 的 num_predict。"
                    )
                return clean

            if raw.strip():
                return (
                    "❌ 模型只返回了思考内容，没有生成可展示回复。"
                    "请重试，或把 deepseek-r1:14b 的 num_predict 调大。"
                )

            return "❌ 模型返回为空，请检查 Ollama 模型是否正常运行"

        except requests.exceptions.ConnectionError:
            return "❌ 无法连接 Ollama，请检查服务是否启动"
        except requests.exceptions.Timeout:
            return "❌ Ollama 响应超时，请稍后重试"
        except Exception as e:
            return f"❌ 模型调用失败：{e}"

    @staticmethod
    def quick_chat(
        messages: List[dict],
        temperature: float = OLLAMA_CHAT_TEMPERATURE,
    ) -> str:
        """快速对话（问诊用）"""
        model_config = MODELS["inquiry"]
        return OllamaService.chat(
            messages,
            temperature=temperature,
            max_tokens=model_config.get("max_tokens", OLLAMA_CHAT_MAX_TOKENS),
            model=model_config["name"],
        )
