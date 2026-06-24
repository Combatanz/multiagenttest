# -*- coding: utf-8 -*-
"""
问诊 Agent 主模块
"""
import hashlib
from typing import Dict, Optional

from backend.models.session import AgentState, InquirySession
from backend.utils import extract_info, now_str

from .inquiry_skills import (
    chat_with_user,
    should_generate_report,
)
from .synthesis_agent import SynthesisAgent
from .vision_agent import VisionAgent


class InquiryAgent:
    """问诊 Agent"""

    def __init__(self):
        self.sessions: Dict[str, InquirySession] = {}
        self.vision_agent = VisionAgent()
        self.synthesis_agent = SynthesisAgent()

    def get_or_create_session(self, phone: str = "") -> InquirySession:
        """获取或创建会话"""
        session_id = phone or "__default__"

        if (
            session_id not in self.sessions
            or self.sessions[session_id].state == AgentState.IDLE
        ):
            self.sessions[session_id] = InquirySession(phone=phone)

        return self.sessions[session_id]

    def process_message(
        self,
        user_input: str,
        phone: str = "",
        upload_image_b64: Optional[str] = None,
    ) -> Dict:
        """
        处理用户消息
        返回: {
            "reply": str,  # AI回复
            "session_state": InquirySession,
            "report": str,  # 如果生成了报告
            "is_complete": bool,
        }
        """
        session = self.get_or_create_session(phone)

        # 拍照/上传舌面图片后，先用 qwen3-vl:8b 生成舌面中间报告。
        if upload_image_b64:
            self._ensure_vision_report(session, upload_image_b64)

        session.turn += 1
        extract_info(user_input, session.collected)

        # 检查是否应该生成报告
        force_report = any(
            kw in user_input
            for kw in ["生成报告", "出报告", "够了", "开始分析", "直接分析"]
        )

        if should_generate_report(
            session.collected,
            image_b64=session.image_b64,
            force=force_report,
        ):
            # 最终报告由 qwen3.5:9b 整合：舌面报告 + deepseek 问诊对话 + 结构化问诊结果。
            session.state = AgentState.ANALYZING
            report = self._generate_final_report(session)

            return {
                "reply": "✅ 报告已生成",
                "session_state": session,
                "report": report,
                "is_complete": True,
            }

        else:
            # 继续问诊
            session.state = AgentState.COLLECTING
            reply = chat_with_user(
                user_input,
                session.collected,
                session.history,
            )

            # 保存历史
            session.history.append({"role": "user", "content": user_input})
            session.history.append({"role": "assistant", "content": reply})
            session.inquiry_result = dict(session.collected)
            self._record_trace(
                session,
                "inquiry_turn",
                {
                    "model": "deepseek-r1:14b",
                    "user_input": user_input,
                    "assistant_reply": reply,
                    "collected": dict(session.collected),
                },
            )

            return {
                "reply": reply,
                "session_state": session,
                "report": "",
                "is_complete": False,
            }

    def reset_session(self, phone: str = "") -> None:
        """重置会话"""
        session_id = phone or "__default__"
        if session_id in self.sessions:
            del self.sessions[session_id]

    def _ensure_vision_report(
        self,
        session: InquirySession,
        image_b64: str,
    ) -> None:
        """分析新上传的舌面图，并把 qwen3-vl 输出保存为中间变量。"""
        image_hash = hashlib.sha256(image_b64.encode("utf-8")).hexdigest()
        if session.image_hash == image_hash and (
            session.vision_report or session.vision_raw_response
        ):
            return

        session.image_b64 = image_b64
        session.image_hash = image_hash
        session.state = AgentState.ANALYZING

        result = self.vision_agent.analyze_tongue(image_b64)
        diagnosis = result.get("diagnosis") or {}

        session.vision_report = diagnosis
        session.vision_raw_response = result.get("raw_response", "")
        self._record_trace(
            session,
            "vision_analysis",
            {
                "model": "qwen3-vl:8b",
                "status": result.get("status"),
                "diagnosis": diagnosis,
                "raw_response": session.vision_raw_response,
                "error": result.get("error", ""),
            },
        )

    def _generate_final_report(self, session: InquirySession) -> str:
        """调用 qwen3.5:9b 生成最终报告。"""
        session.inquiry_result = dict(session.collected)
        vision_payload = None
        if session.vision_report or session.vision_raw_response:
            vision_payload = dict(session.vision_report)
            if session.vision_raw_response:
                vision_payload["raw_response"] = session.vision_raw_response

        report = self.synthesis_agent.generate_report(
            inquiry_info=session.inquiry_result,
            vision_report=vision_payload,
            dialog_history=session.history,
        )

        session.state = AgentState.REPORT
        session.final_report = report
        self._record_trace(
            session,
            "final_synthesis",
            {
                "model": "qwen3.5:9b",
                "has_vision_report": vision_payload is not None,
                "inquiry_result": dict(session.inquiry_result),
                "dialog_turns": len(session.history),
            },
        )
        return report

    @staticmethod
    def _record_trace(
        session: InquirySession,
        stage: str,
        payload: Dict,
    ) -> None:
        """记录本轮多 Agent 工作流的关键中间结果。"""
        session.workflow_trace.append({
            "time": now_str(),
            "stage": stage,
            "payload": payload,
        })


# 全局单例
_agent_instance: Optional[InquiryAgent] = None


def get_inquiry_agent() -> InquiryAgent:
    """获取全局 Agent 实例"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = InquiryAgent()
    return _agent_instance
