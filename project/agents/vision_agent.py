# -*- coding: utf-8 -*-
"""
Vision Agent - 舌面观察专用 Agent
使用 qwen3-vl:8b 模型进行舌面图像识别和体质倾向观察
"""
from typing import Optional, Dict
import json

from backend.services.ollama_service import OllamaService
from config.settings import MODELS


class VisionAgent:
    """舌面观察 Agent"""

    # 舌面观察提示词
    VISION_SYSTEM_PROMPT = """你是一位体质检测顾问。
你需要根据用户上传的舌面图像进行舌面观察，输出体质倾向参考。
注意：不要使用诊断、治疗、疾病、病因、医院、检查、处方、药物等医疗化表达。

请按以下格式观察舌面：

1. 舌质观察：
   - 颜色：淡白、淡、淡红、红、绛红、黄腻等
   - 胖大：是否胖大、齿痕情况
   - 瘦薄：是否瘦薄、干燥情况

2. 舌苔观察：
   - 厚薄：薄苔、厚苔
   - 颜色：白苔、黄苔、灰苔、黑苔
   - 腐腻：是否腐腻、是否光剥

3. 舌形：整体舌形描述

4. 体质倾向参考：
   - 体质倾向
   - 状态解读
   - 建议调理方向

请生成 JSON 格式的观察结果，包含以下字段：
{
    "舌质": "描述",
    "舌苔": "描述",
    "舌形": "描述",
    "体质": "体质类型",
    "状态解读": "体质状态参考",
    "建议": "调理建议"
}

注意：输出必须是有效的 JSON 格式！"""

    def __init__(self):
        """初始化 Vision Agent"""
        self.model_config = MODELS["vision"]
        self.model_name = self.model_config["name"]

    def analyze_tongue(self, image_b64: str) -> Dict:
        """
        观察舌面图像
        
        Args:
            image_b64: 舌面图片的 base64 编码
            
        Returns:
            观察结果字典
        """
        # 构建消息
        messages = [
            {
                "role": "system",
                "content": self.VISION_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": "请观察这张舌面图像，并给出体质倾向参考",
                "_has_image": True
            }
        ]

        # 调用 Ollama
        try:
            result_text = OllamaService.chat(
                messages=messages,
                image_b64=image_b64,
                model=self.model_name,
                temperature=self.model_config["temperature"],
                max_tokens=self.model_config["max_tokens"]
            )

            # 尝试解析 JSON
            diagnosis = self._parse_diagnosis(result_text)
            return {
                "status": "success",
                "diagnosis": diagnosis,
                "raw_response": result_text
            }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "diagnosis": {}
            }

    @staticmethod
    def _parse_diagnosis(text: str) -> Dict:
        """
        从模型输出中解析舌面观察结果
        
        Args:
            text: 模型的原始输出
            
        Returns:
            观察结果字典
        """
        # 尝试提取 JSON
        try:
            # 查找 JSON 块
            start = text.find("{")
            end = text.rfind("}") + 1
            
            if start >= 0 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        # 如果 JSON 解析失败，返回原始文本
        return {
            "舌质": "解析失败",
            "舌苔": "解析失败",
            "舌形": "解析失败",
            "体质": "未知",
            "状态解读": text,
            "建议": "请确认图像清晰度"
        }

    def get_summary(self, diagnosis: Dict) -> str:
        """
        获取观察摘要文本
        
        Args:
            diagnosis: 观察结果字典
            
        Returns:
            摘要文本
        """
        template = """
【舌面观察报告】

舌质：{舌质}
舌苔：{舌苔}
舌形：{舌形}

体质类型：{体质}
状态解读：{状态解读}
调理建议：{建议}
"""
        return template.format(**diagnosis)
