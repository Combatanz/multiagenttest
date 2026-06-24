# -*- coding: utf-8 -*-
"""
Synthesis Agent - 报告整合专用 Agent
使用 qwen3.5:9b 模型整合视觉报告和问诊信息，生成最终报告
"""
from typing import Optional, Dict, List
import re

from backend.services.ollama_service import OllamaService
from config.settings import MODELS, CONSTITUTION_PRODUCT_MAP


class SynthesisAgent:
    """报告整合 Agent"""

    def __init__(self):
        """初始化 Synthesis Agent"""
        self.model_config = MODELS["synthesis"]
        self.model_name = self.model_config["name"]

    def generate_report(
        self,
        inquiry_info: Dict[str, str],
        vision_report: Optional[Dict] = None,
        dialog_history: Optional[List[Dict]] = None
    ) -> str:
        """
        生成最终报告
        
        Args:
            inquiry_info: 问诊收集的信息
            vision_report: Vision Agent 的舌面诊断（可选）
            dialog_history: 完整的对话历史（可选）
            
        Returns:
            生成的最终体质状态与建议（Markdown格式，7个部分）
        """
        # 加载系统提示词
        system_prompt = self._load_system_prompt()

        # 构建用户提示
        user_prompt = self._build_user_prompt(
            inquiry_info,
            vision_report,
            dialog_history
        )

        # 构建消息
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]

        # 调用模型
        report = OllamaService.chat(
            messages=messages,
            model=self.model_name,
            temperature=self.model_config["temperature"],
            max_tokens=self.model_config["max_tokens"]
        )

        report = self._sanitize_sensitive_terms(report)

        # 验证报告完整性
        report = self._ensure_complete_report(report)
        report = self._ensure_product_recommendations(report)

        return report

    @staticmethod
    def _load_system_prompt() -> str:
        """加载系统提示词"""
        try:
            from pathlib import Path
            prompt_file = Path(__file__).parent.parent / "prompts" / "system_prompt.txt"
            if prompt_file.exists():
                return prompt_file.read_text(encoding="utf-8")
        except Exception:
            pass

        # 默认提示词
        return """你是一位体质检测顾问。
请根据提供的信息生成一份完整的体质状态与调理建议。
全程不要使用医疗化表达，不要出现：诊断、治疗、病因、疾病、检查、医院、处方、药物等词。

报告必须包含以下 7 个部分（缺一不可）：
## 1. 身体状态概览
## 2. 舌面观察与问答要点
## 3. 体质辨别
## 4. 调理方向
## 5. 饮食推荐
## 6. 按摩点与艾灸点
## 7. 推荐产品

请确保内容温和、完整、易于理解，只作为日常体质管理参考。"""

    def _build_user_prompt(
        self,
        inquiry_info: Dict[str, str],
        vision_report: Optional[Dict],
        dialog_history: Optional[List[Dict]]
    ) -> str:
        """构建用户提示"""
        prompt_parts = []

        # 添加舌面诊断信息
        if vision_report:
            prompt_parts.append("【舌面观察信息】")
            for key, value in vision_report.items():
                if key not in {"raw_response", "status"}:
                    prompt_parts.append(f"- {key}：{value}")
            raw_response = vision_report.get("raw_response")
            if raw_response:
                prompt_parts.append("")
                prompt_parts.append("【qwen3-vl:8b 舌面观察原始输出】")
                prompt_parts.append(str(raw_response))
            prompt_parts.append("")
        else:
            prompt_parts.append("【舌面观察信息】")
            prompt_parts.append("- 用户未上传舌面/面部图像，本次跳过视觉观察，仅根据问答内容整理。")
            prompt_parts.append("")

        # 添加问诊信息
        if inquiry_info:
            prompt_parts.append("【问答收集信息】")
            for field, value in inquiry_info.items():
                prompt_parts.append(f"- {field}：{value}")
            prompt_parts.append("")

        # 添加问诊对话
        if dialog_history:
            prompt_parts.append("【deepseek-r1:14b 问答记录】")
            for msg in dialog_history[-20:]:
                role = "用户" if msg.get("role") == "user" else "问答模型"
                content = str(msg.get("content", "")).strip()
                if content:
                    prompt_parts.append(f"{role}：{content}")
            prompt_parts.append("")

        prompt_parts.append("【产品推荐表，必须严格使用，不可编造】")
        for constitution, item in CONSTITUTION_PRODUCT_MAP.items():
            prompt_parts.append(
                f"- {constitution}：{item['oil']} + {item['tea']}（{item['mech']}）"
            )
        prompt_parts.append("")

        prompt_parts.append("""请根据以上信息，严格按照项目指示词生成完整的体质状态与调理建议。
必须包含这 7 个章节：
## 1. 身体状态概览
## 2. 舌面观察与问答要点
## 3. 体质辨别
## 4. 调理方向
## 5. 饮食推荐
## 6. 按摩点与艾灸点
## 7. 推荐产品

输出要求：
- 语气要温柔、轻松、有一点陪伴感，像在认真陪用户整理，不要机械罗列。
- 不要出现诊断、治疗、病因、疾病、检查、医院、处方、药物等医疗化词语。
- 不要说“建议就医/去医院/做检查”，可改为“如持续明显不适，建议寻求线下专业人士帮助”。
- 按摩点与艾灸点要给出具体点位和温和频率，例如足三里、三阴交、合谷、太冲、中脘、关元、神阙、涌泉、内关等。
- 饮食推荐要具体到可吃、少吃、饮品或茶饮方向。
- 第7节推荐产品必须从产品推荐表选择，写出精油和茶饮名称，不能编造产品。""")

        return "\n".join(prompt_parts)

    @staticmethod
    def _extract_key_points(dialog_history: List[Dict]) -> List[str]:
        """从对话历史中提取关键信息"""
        key_points = []
        for msg in dialog_history:
            if msg.get("role") == "user":
                content = msg.get("content", "")
                # 简单的关键词提取
                if any(keyword in content for keyword in ["症状", "痛", "疲劳", "失眠"]):
                    key_points.append(content[:100])  # 截取前100字
        return key_points[:5]  # 最多5条关键点

    @staticmethod
    def _ensure_complete_report(report: str) -> str:
        """确保报告包含所有7个部分"""
        required_sections = [
            "## 1. 身体状态概览",
            "## 2. 舌面观察与问答要点",
            "## 3. 体质辨别",
            "## 4. 调理方向",
            "## 5. 饮食推荐",
            "## 6. 按摩点与艾灸点",
            "## 7. 推荐产品"
        ]

        # 检查缺失的部分
        missing = []
        for section in required_sections:
            if section not in report and section.split(". ")[1] not in report:
                missing.append(section)

        # 如果缺失部分，添加占位符
        if missing:
            report += "\n\n【补充信息】\n"
            for section in missing:
                report += f"\n{section}\n（信息待补充）\n"

        return report

    @staticmethod
    def _ensure_product_recommendations(report: str) -> str:
        """确保报告第7节包含项目产品表中的精油和茶饮。"""
        found = [
            constitution
            for constitution in CONSTITUTION_PRODUCT_MAP
            if constitution in report
        ]
        if not found:
            found = ["平和质"]

        lines = ["## 7. 推荐产品", ""]
        for constitution in found[:2]:
            item = CONSTITUTION_PRODUCT_MAP[constitution]
            lines.append(f"**{constitution}**：{item['oil']} + {item['tea']}")
            lines.append(f"- 体质提示：{item['mech']}")
            lines.append("- 使用建议：按日常调理节奏温和搭配即可，先从少量、低频开始观察感受。")
            lines.append("")
        recommendation = "\n".join(lines).strip()

        pattern = r"## 7[\.、]?\s*推荐产品[\s\S]*?(?=\n##\s+\d|$)"
        if re.search(pattern, report):
            return re.sub(pattern, recommendation, report).strip()
        return f"{report.rstrip()}\n\n{recommendation}"

    @staticmethod
    def _sanitize_sensitive_terms(text: str) -> str:
        """将医疗化表达替换为体质管理表达。"""
        replacements = {
            "## 1. 整体情况": "## 1. 身体状态概览",
            "## 2. 舌象/面象分析": "## 2. 舌面观察与问答要点",
            "## 3. 体质特征": "## 3. 体质辨别",
            "## 5. 日常建议": "## 5. 饮食推荐",
            "## 6. 体质类型": "## 6. 按摩点与艾灸点",
            "中医四诊报告": "体质状态与调理建议",
            "四诊报告": "体质建议",
            "四诊分析报告": "体质状态分析",
            "主诉症状": "主要反馈",
            "病程时长": "持续时间",
            "既往病史": "过往健康情况",
            "诊断": "体质判断",
            "初步体质判断": "体质倾向参考",
            "治疗": "调理",
            "病因": "可能影响因素",
            "疾病": "健康困扰",
            "症状": "身体反馈",
            "医院": "线下专业机构",
            "就医": "寻求线下专业人士帮助",
            "检查": "了解",
            "处方": "方案",
            "药物": "调理品",
            "病理": "状态",
            "患者": "用户",
            "医生": "专业人士",
            "医疗": "体质管理",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def add_product_recommendations(
        self,
        report: str,
        constitution: str
    ) -> str:
        """
        添加体质相关的产品推荐
        
        Args:
            report: 原始报告
            constitution: 体质类型
            
        Returns:
            添加了产品推荐的报告
        """
        if constitution not in CONSTITUTION_PRODUCT_MAP:
            return report

        product_info = CONSTITUTION_PRODUCT_MAP[constitution]
        recommendation = f"""
## 7. 推荐产品

根据您的 {constitution} 体质，推荐以下产品：

**精油**：{product_info['oil']}
**茶饮**：{product_info['tea']}

这些产品特别为您的体质设计，能更好地调理您的身体。"""

        # 替换或添加第7部分
        pattern = r"## 7\. 推荐产品[\s\S]*?(?=##|$)"
        if re.search(pattern, report):
            report = re.sub(pattern, recommendation, report)
        else:
            report += recommendation

        return report
