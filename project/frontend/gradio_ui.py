# -*- coding: utf-8 -*-
"""
Gradio 管理后台 UI

首页拆分为舌面测试、问诊测试、脉诊测试、整体测试、设备监管五个入口。
"""
import base64
import io
from typing import Dict, List, Tuple

import gradio as gr
from PIL import Image

from agents import get_inquiry_agent
from agents.inquiry_skills import chat_with_user
from backend.models.session import AgentState
from backend.utils import extract_info
from config.settings import REQUIRED_FIELDS


agent = get_inquiry_agent()


UI_CSS = """
.sw-home {
  background: linear-gradient(135deg,#fff9f0,#fdf5e4);
  border: 1px solid #ead8b8;
  border-radius: 14px;
  padding: 24px;
}

.sw-home .sw-page-title {
  font-size: 2rem;
  font-weight: 700;
  color: #3d2b11;
  margin-bottom: 6px;
}

.sw-home .sw-muted {
  font-size: .92rem;
  letter-spacing: .18rem;
  color: #72592b;
}

.sw-button-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  max-width: 980px;
  margin: 0 auto 18px;
}

.sw-button-grid .sw-entry {
  width: 100%;
}

.sw-button-grid .sw-entry .gr-button,
.sw-button-grid .sw-entry button,
.sw-button-grid .sw-entry div[role="button"],
.sw-entry .gr-button,
.sw-entry button,
.sw-entry div[role="button"] {
  min-height: 130px !important;
  width: 100% !important;
  border-radius: 18px !important;
  border: 1px solid rgba(216, 181, 111, .45) !important;
  background: linear-gradient(180deg, rgba(255,250,240,.98), rgba(244,223,185,.95)) !important;
  color: #5b3b06 !important;
  font-size: 1.05rem !important;
  font-weight: 700 !important;
  box-shadow: 0 18px 40px rgba(97,58,18,.10) !important;
  padding: 18px !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
}

.sw-button-grid .sw-entry button:hover,
.sw-button-grid .sw-entry .gr-button:hover,
.sw-button-grid .sw-entry div[role="button"]:hover,
.sw-entry button:hover,
.sw-entry .gr-button:hover,
.sw-entry div[role="button"]:hover {
  border-color: #c8861a !important;
  box-shadow: 0 20px 48px rgba(150,103,26,.18) !important;
}

.sw-device-row {
  grid-column: 1 / -1;
}

button.sw-entry,
button.sw-entry .gr-button,
button.sw-entry div[role="button"],
.sw-entry button,
.sw-entry div[role="button"] {
  min-height: 130px !important;
  width: 100% !important;
  border-radius: 18px !important;
  border: 1px solid rgba(216, 181, 111, .45) !important;
  background: linear-gradient(180deg, rgba(255,250,240,.98), rgba(244,223,185,.95)) !important;
  color: #5b3b06 !important;
  font-size: 1.05rem !important;
  font-weight: 700 !important;
  box-shadow: 0 18px 40px rgba(97,58,18,.10) !important;
  padding: 18px !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
}

button.sw-entry:hover,
button.sw-entry .gr-button:hover,
button.sw-entry div[role="button"]:hover,
.sw-entry button:hover,
.sw-entry div[role="button"]:hover {
  border-color: #c8861a !important;
  box-shadow: 0 20px 48px rgba(150,103,26,.18) !important;
}

.sw-card {
  background: #fffdf8;
  border: 1px solid #ead8b8;
  border-radius: 14px;
  padding: 16px;
}
"""


def image_to_b64(upload_img: Image.Image) -> str:
    """将 Gradio 图像转为 base64。"""
    if upload_img is None:
        return ""
    img = upload_img if isinstance(upload_img, Image.Image) else Image.fromarray(upload_img)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def build_camera_html() -> str:
    """构建网页摄像头拍摄界面 HTML。"""
    return """
    <div id="tongue_camera_container" style="background: #f9f6f0; border: 1px solid #e8d5b0; border-radius: 12px; padding: 16px; margin-bottom: 16px;">
        <div style="text-align: center; margin-bottom: 12px; font-weight: 600; color: #8a5b10;">
            🎥 网页摄像头实时拍摄
        </div>
        <div style="display: flex; gap: 8px; margin-bottom: 12px; justify-content: center;">
            <button id="tongue_camera_btn" style="
                padding: 10px 20px; 
                background: #c8861a; 
                color: white; 
                border: none; 
                border-radius: 6px; 
                cursor: pointer; 
                font-weight: 600;
                font-size: 14px;
            " onclick="window.tongueStartCamera(this)">📷 启动摄像头</button>
            <button id="tongue_upload_btn" style="
                padding: 10px 20px; 
                background: #d8b56f; 
                color: #5b3b06; 
                border: none; 
                border-radius: 6px; 
                cursor: pointer; 
                font-weight: 600;
                font-size: 14px;
            " onclick="document.getElementById('tongue_file_input').click()">📁 上传图像</button>
        </div>
        <input type="file" id="tongue_file_input" accept="image/*" style="display:none;" onchange="window.tongueHandleFileUpload(event)">
        <div id="tongue_camera_view" style="display: none; text-align: center;">
            <video id="tongue_video" style="width: 100%; max-width: 400px; border-radius: 8px; background: #000; margin-bottom: 12px;" autoplay playsinline webkit-playsinline></video>
            <canvas id="tongue_canvas" style="display: none;"></canvas>
            <div style="display: flex; gap: 8px; justify-content: center;">
                <button id="tongue_shoot_btn" style="
                    padding: 12px 24px; 
                    background: #4CAF50; 
                    color: white; 
                    border: none; 
                    border-radius: 6px; 
                    cursor: pointer; 
                    font-weight: 600;
                    font-size: 14px;
                " onclick="window.tongueShootPhoto()">📸 拍摄</button>
                <button style="
                    padding: 12px 24px; 
                    background: #999; 
                    color: white; 
                    border: none; 
                    border-radius: 6px; 
                    cursor: pointer; 
                    font-weight: 600;
                    font-size: 14px;
                " onclick="window.tongueStopCamera()">❌ 关闭摄像头</button>
            </div>
        </div>
        <div id="tongue_preview" style="display: none; text-align: center; margin-top: 12px;">
            <div style="font-size: 14px; color: #8a5b10; margin-bottom: 8px;">✅ 图像已拍摄，点击下方"生成舌面观察报告"按钮</div>
            <img id="tongue_preview_img" style="max-width: 100%; border-radius: 8px; max-height: 200px;">
        </div>
    </div>
    
    <script>
    window.tongueStreamRef = null;
    window.tongueCurrentImageB64 = null;
    
    // 辅助函数：更新Gradio隐藏Textbox的值
    window.updateTongueCameraB64 = function(b64Value) {
        // 查找隐藏的Textbox并更新其值
        const textboxes = document.querySelectorAll('textarea[id*="tongue"], input[id*="tongue"][type="text"]');
        for (let tb of textboxes) {
            if (tb.value === '' || tb.getAttribute('data-tongue-camera') === 'true') {
                tb.value = b64Value;
                tb.setAttribute('data-tongue-camera', 'true');
                // 触发change事件以通知Gradio
                tb.dispatchEvent(new Event('change', { bubbles: true }));
                tb.dispatchEvent(new Event('input', { bubbles: true }));
                break;
            }
        }
    };
    
    window.tongueStartCamera = async function(btn) {
        try {
            const constraints = {
                video: { 
                    facingMode: 'user', 
                    width: {ideal: 1280}, 
                    height: {ideal: 720} 
                },
                audio: false
            };
            
            window.tongueStreamRef = await navigator.mediaDevices.getUserMedia(constraints);
            const video = document.getElementById('tongue_video');
            video.srcObject = window.tongueStreamRef;
            
            document.getElementById('tongue_camera_btn').style.display = 'none';
            document.getElementById('tongue_upload_btn').style.display = 'none';
            document.getElementById('tongue_camera_view').style.display = 'block';
            document.getElementById('tongue_preview').style.display = 'none';
        } catch(e) {
            alert('无法启动摄像头：' + e.message + '\\n\\n请检查浏览器权限或尝试上传图像');
        }
    };
    
    window.tongueShootPhoto = function() {
        const video = document.getElementById('tongue_video');
        const canvas = document.getElementById('tongue_canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        ctx.drawImage(video, 0, 0);
        
        const imageData = canvas.toDataURL('image/jpeg', 0.85);
        window.tongueCurrentImageB64 = imageData;
        
        const previewImg = document.getElementById('tongue_preview_img');
        previewImg.src = imageData;
        document.getElementById('tongue_preview').style.display = 'block';
        
        // 更新隐藏的Textbox
        window.updateTongueCameraB64(imageData);
        
        window.tongueStopCamera();
    };
    
    window.tongueStopCamera = function() {
        if (window.tongueStreamRef) {
            window.tongueStreamRef.getTracks().forEach(t => t.stop());
            window.tongueStreamRef = null;
        }
        document.getElementById('tongue_camera_view').style.display = 'none';
        document.getElementById('tongue_camera_btn').style.display = 'inline-block';
        document.getElementById('tongue_upload_btn').style.display = 'inline-block';
    };
    
    window.tongueHandleFileUpload = function(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            const img = new Image();
            img.onload = function() {
                const canvas = document.getElementById('tongue_canvas');
                canvas.width = img.width;
                canvas.height = img.height;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0);
                window.tongueCurrentImageB64 = canvas.toDataURL('image/jpeg', 0.85);
                
                const previewImg = document.getElementById('tongue_preview_img');
                previewImg.src = window.tongueCurrentImageB64;
                document.getElementById('tongue_preview').style.display = 'block';
                
                // 更新隐藏的Textbox
                window.updateTongueCameraB64(window.tongueCurrentImageB64);
            };
            img.src = e.target.result;
        };
        reader.readAsDataURL(file);
    };
    </script>
    """


def build_progress_html(session) -> str:
    """构建整体测试的问答进度 HTML。"""
    total = len(REQUIRED_FIELDS)
    filled = len([f for f in REQUIRED_FIELDS if f in session.collected])
    pct = int(filled / total * 100) if total else 0
    has_img = "已上传" if session.image_b64 else "未上传"

    state_map = {
        AgentState.IDLE: ("等待开始", "#888"),
        AgentState.COLLECTING: ("问答进行中", "#d97706"),
        AgentState.ANALYZING: ("AI 分析中...", "#4f46e5"),
        AgentState.REPORT: ("报告已完成", "#16a34a"),
    }
    state_txt, clr = state_map.get(session.state, ("等待", "#888"))

    field_tags = "".join(
        f'<span style="font-size:.75rem;padding:3px 9px;border-radius:10px;'
        f'background:{"#e6f9f0" if f in session.collected else "#f5f5f5"};'
        f'color:{"#15803d" if f in session.collected else "#888"};'
        f'border:1px solid {"#86efac" if f in session.collected else "#ddd"};'
        f'margin:2px;">{f}{" ✓" if f in session.collected else ""}</span>'
        for f in REQUIRED_FIELDS
    )

    return f"""<div class="sw-card" style="margin-bottom:10px;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;font-size:.85rem;">
        <span style="font-weight:600;color:{clr};">{state_txt}</span>
        <span style="color:#aaa;font-size:.72rem;margin-left:auto;">图像：{has_img} · 第{session.turn}轮</span>
      </div>
      <div style="background:#f0f0f0;border-radius:6px;height:5px;margin-bottom:6px;overflow:hidden;">
        <div style="width:{pct}%;background:#c8861a;height:5px;border-radius:6px;transition:width .4s;"></div>
      </div>
      <div style="font-size:.72rem;color:#888;margin-bottom:8px;">{filled}/{total} 字段 · {pct}%</div>
      <div style="display:flex;flex-wrap:wrap;gap:3px;">{field_tags}</div>
    </div>"""


def build_collected_html(collected: Dict[str, str]) -> str:
    """构建独立问诊的收集状态。"""
    filled = len([f for f in REQUIRED_FIELDS if f in collected])
    total = len(REQUIRED_FIELDS)
    tags = "".join(
        f'<span style="font-size:.75rem;padding:3px 9px;border-radius:10px;'
        f'background:{"#e6f9f0" if f in collected else "#f5f5f5"};'
        f'color:{"#15803d" if f in collected else "#888"};'
        f'border:1px solid {"#86efac" if f in collected else "#ddd"};'
        f'margin:2px;">{f}{" ✓" if f in collected else ""}</span>'
        for f in REQUIRED_FIELDS
    )
    return f"""<div class="sw-card">
      <div style="font-weight:600;color:#8a5b10;margin-bottom:8px;">问诊信息整理：{filled}/{total}</div>
      <div style="display:flex;flex-wrap:wrap;gap:3px;">{tags}</div>
    </div>"""


def build_face_overlay_html() -> str:
    """摄像头/上传区域的半透明辅助轮廓。"""
    return """
    <div class="sw-card sw-guide">
      <svg viewBox="0 0 520 360" aria-label="面部与舌面辅助轮廓">
        <path d="M260 34 C352 34 414 102 414 190 C414 276 350 334 260 334 C170 334 106 276 106 190 C106 102 168 34 260 34Z"
              fill="none" stroke="#9d6b1b" stroke-width="5" opacity=".86"/>
        <path d="M144 86 C122 110 108 142 106 180 M376 86 C398 110 412 142 414 180"
              fill="none" stroke="#9d6b1b" stroke-width="5" opacity=".62"/>
        <path d="M144 294 C170 320 208 334 260 334 M376 294 C350 320 312 334 260 334"
              fill="none" stroke="#9d6b1b" stroke-width="5" opacity=".62"/>
        <path d="M158 152 H362 M170 226 H350"
              fill="none" stroke="#9d6b1b" stroke-width="3" stroke-dasharray="10 12" opacity=".42"/>
        <path d="M214 238 C238 258 282 258 306 238 C300 296 282 330 260 344 C238 330 220 296 214 238Z"
              fill="#c8861a" opacity=".10" stroke="#9d6b1b" stroke-width="4"/>
      </svg>
      <div class="sw-guide-text">拍照时让面部落在大轮廓内，横向虚线用于对齐眼部和口部高度，舌面尽量落在下方半透明区域。</div>
    </div>
    """


def page_updates(active: str) -> Tuple:
    pages = ("home", "tongue", "inquiry", "pulse", "overall", "device")
    return tuple(gr.update(visible=(page == active)) for page in pages)


def empty_inquiry_state() -> Dict:
    return {"collected": {}, "history": []}


def process_agent_message(
    user_input: str,
    phone: str,
    upload_img: Image.Image,
    history: list,
    session_state: Dict,
) -> Tuple:
    """整体测试：沿用原完整流程。"""
    phone = (phone or "").strip()
    user_input = (user_input or "").strip()

    if not user_input:
        return history, gr.update(), gr.update(), session_state

    image_b64 = image_to_b64(upload_img)

    result = agent.process_message(
        user_input=user_input,
        phone=phone,
        upload_image_b64=image_b64 or None,
    )

    session = result["session_state"]
    reply = result["reply"]
    report = result["report"]
    is_complete = result["is_complete"]

    new_history = (history or []) + [[user_input, reply]]
    progress_html = build_progress_html(session)
    report_md = f"## 最终身体状态与调理建议\n\n{report}" if is_complete else ""

    return new_history, progress_html, report_md, {"sess_id": phone or "__default__"}


def generate_tongue_report(upload_img: Image.Image, camera_b64: str = "") -> str:
    """独立舌面测试：只基于图像生成报告。
    
    支持两种方式：
    1. 通过JavaScript摄像头拍摄的base64图像
    2. 通过Gradio上传的图像
    """
    # 优先使用JavaScript摄像头拍摄的图像
    image_b64 = None
    if camera_b64 and camera_b64.startswith("data:image"):
        try:
            image_b64 = camera_b64.split(",")[1] if "," in camera_b64 else camera_b64
        except:
            pass
    
    # 如果没有摄像头图像，使用上传的图像
    if not image_b64:
        image_b64 = image_to_b64(upload_img)
    
    if not image_b64:
        return "❌ 请先拍照或上传一张清晰的舌面图像。"

    try:
        result = agent.vision_agent.analyze_tongue(image_b64)
        if result.get("status") != "success":
            error_msg = result.get("error", "请稍后再试")
            return f"❌ 舌面图像暂时没有分析成功：{error_msg}\n\n请检查：\n- 图像是否清晰\n- 光线是否充足\n- 是否包含完整的舌面\n\n建议重新拍照后再试。"

        diagnosis = result.get("diagnosis") or {}
        vision_payload = dict(diagnosis)
        if result.get("raw_response"):
            vision_payload["raw_response"] = result["raw_response"]

        # 生成综合舌面报告
        report = agent.synthesis_agent.generate_report(
            inquiry_info={},
            vision_report=vision_payload,
            dialog_history=[],
        )
        
        if not report or report.strip() == "":
            return "❌ 报告生成失败，请检查模型服务是否正常运行。"
        
        return f"## ✅ 舌面观察报告\n\n{report}"
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        return f"❌ 报告生成过程出错：{str(e)}\n\n详细错误：\n```\n{error_detail}\n```"


def inquiry_chat(user_input: str, history: list, state: Dict) -> Tuple:
    """独立问诊：只聊天和收集信息，不自动生成最终报告。"""
    user_input = (user_input or "").strip()
    if not state:
        state = empty_inquiry_state()
    if not user_input:
        return history or [], state, build_collected_html(state["collected"]), ""

    collected = state.setdefault("collected", {})
    dialog_history: List[Dict[str, str]] = state.setdefault("history", [])

    extract_info(user_input, collected)
    reply = chat_with_user(user_input, collected, dialog_history)
    dialog_history.append({"role": "user", "content": user_input})
    dialog_history.append({"role": "assistant", "content": reply})

    new_history = (history or []) + [[user_input, reply]]
    return new_history, state, build_collected_html(collected), ""


def generate_inquiry_report(state: Dict) -> str:
    """独立问诊报告：点击按钮后再交给 qwen3.5:9b 整理。"""
    if not state:
        state = empty_inquiry_state()
    collected = state.get("collected") or {}
    dialog_history = state.get("history") or []
    if not collected and not dialog_history:
        return "请先完成至少一轮问诊，再生成问诊报告。"

    report = agent.synthesis_agent.generate_report(
        inquiry_info=collected,
        vision_report=None,
        dialog_history=dialog_history,
    )
    return f"## 问诊整理报告\n\n{report}"


def reset_agent(phone):
    sess_id = (phone or "").strip() or "__default__"
    agent.reset_session(sess_id)
    return [], build_progress_html(agent.get_or_create_session(sess_id)), "", {}


def reset_inquiry():
    state = empty_inquiry_state()
    return [], state, build_collected_html(state["collected"]), ""


def create_gradio_ui() -> gr.Blocks:
    """创建 Gradio UI。"""
    import time
    cache_bust = int(time.time() * 1000)  # 强制刷新缓存
    
    with gr.Blocks(title="蔡文姬 · 管理后台") as interface:
        # 强制禁用浏览器缓存
        gr.HTML(f"""
        <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
        <meta http-equiv="Pragma" content="no-cache" />
        <meta http-equiv="Expires" content="0" />
        <!-- 缓存破坏器: {cache_bust} -->
        <div style="background:linear-gradient(135deg,#fff9f0,#fdf5e4);padding:18px 32px;border-bottom:2px solid #e8d5b0;">
          <div style="font-family:'Noto Serif SC',serif;font-size:1.4rem;font-weight:700;color:#2d2d2d;">
            有方大健康 · <span style="color:#c8861a;">蔡文姬</span> 管理后台
          </div>
          <div style="font-size:.72rem;color:#8a8174;margin-top:4px;font-family:monospace;">
            iPad 前端访问: <a href="/" style="color:#c8861a;">http://localhost:8000/</a>
          </div>
        </div>""")

        with gr.Tabs():
            with gr.TabItem("首页"):
                with gr.Column(visible=True) as home_page:
                    gr.HTML("""
                    <style>
                    .sw-home {
                      background: linear-gradient(135deg,#fff9f0,#fdf5e4);
                      border: 1px solid #ead8b8;
                      border-radius: 14px;
                      padding: 24px;
                      max-width: 980px;
                      margin: 0 auto 24px;
                      box-shadow: 0 18px 40px rgba(0,0,0,.08);
                    }
                    .sw-home .sw-page-title {
                      font-size: 2rem;
                      font-weight: 700;
                      color: #3d2b11;
                      margin-bottom: 6px;
                    }
                    .sw-home .sw-muted {
                      font-size: .92rem;
                      letter-spacing: .18rem;
                      color: #72592b;
                    }
                    .sw-button-grid {
                      display: grid;
                      grid-template-columns: repeat(2,minmax(0,1fr));
                      grid-gap: 18px;
                      max-width: 980px;
                      margin: 0 auto 18px;
                    }
                    .sw-button-grid .sw-entry {
                      width: 100%;
                    }
                    .sw-button-grid .sw-entry .gr-button,
                    .sw-button-grid .sw-entry button,
                    .sw-entry .gr-button,
                    .sw-entry button,
                    .sw-entry div[role="button"] {
                      min-height: 130px !important;
                      width: 100% !important;
                      border-radius: 18px !important;
                      border: 1px solid rgba(216, 181, 111, .45) !important;
                      background: linear-gradient(180deg, rgba(255,250,240,.98), rgba(244,223,185,.95)) !important;
                      color: #5b3b06 !important;
                      font-size: 1.05rem !important;
                      font-weight: 700 !important;
                      box-shadow: 0 18px 40px rgba(97,58,18,.10) !important;
                      padding: 18px !important;
                      display: inline-flex !important;
                      align-items: center !important;
                      justify-content: center !important;
                      text-align: center !important;
                    }
                    .sw-button-grid .sw-entry button:hover,
                    .sw-button-grid .sw-entry .gr-button:hover,
                    .sw-entry button:hover,
                    .sw-entry .gr-button:hover,
                    .sw-entry div[role="button"]:hover {
                      border-color: #c8861a !important;
                      box-shadow: 0 20px 48px rgba(150,103,26,.18) !important;
                    }
                    .sw-device-row {
                      grid-column: 1 / -1;
                    }
                    </style>
                    <div class="sw-home">
                      <div class="sw-page-title">蔡文姬 · 体质检测</div>
                      <div class="sw-muted">SELECT TEST MODE</div>
                    </div>
                    """)
                    gr.HTML("""
                    <div class=\"sw-button-grid\">
                      <div class=\"sw-entry\"></div>
                      <div class=\"sw-entry\"></div>
                    </div>
                    """)
                    with gr.Row():
                        nav_tongue = gr.Button("舌面测试", elem_classes=["sw-entry"], scale=1)
                        nav_inquiry = gr.Button("问诊测试", elem_classes=["sw-entry"], scale=1)
                    with gr.Row():
                        nav_pulse = gr.Button("脉诊测试", elem_classes=["sw-entry"], scale=1)
                        nav_overall = gr.Button("整体测试", elem_classes=["sw-entry"], scale=1)
                    with gr.Row():
                        nav_device = gr.Button("设备观测", elem_classes=["sw-entry","sw-device-row"], scale=2)

                with gr.Column(visible=False) as tongue_page:
                    with gr.Row():
                        back_from_tongue = gr.Button("返回首页", scale=1)
                        gr.HTML("<div class='sw-page-title'>舌面测试</div>")
                    
                    gr.HTML(build_face_overlay_html())
                    gr.HTML(build_camera_html())
                    
                    # 隐藏的Textbox用来存储摄像头拍摄的图像base64
                    tongue_camera_b64 = gr.Textbox(visible=False, value="")
                    
                    with gr.Row():
                        with gr.Column():
                            gr.HTML("<div style='font-size: 0.9rem; color: #8a5b10; margin-bottom: 12px;'><strong>📤 或者直接上传已拍摄的图像</strong></div>")
                            tongue_image = gr.Image(
                                label="舌面/面部图像（上传备用）",
                                type="pil",
                                height=180,
                            )
                    
                    tongue_generate = gr.Button("🔍 生成舌面观察报告", variant="primary", scale=1)
                    tongue_report = gr.Markdown(value="*拍照或上传后点击按钮，报告只会根据舌面图像整理。*")

                with gr.Column(visible=False) as inquiry_page:
                    with gr.Row():
                        back_from_inquiry = gr.Button("返回首页", scale=1)
                        gr.HTML("<div class='sw-page-title'>问诊测试</div>")
                    gr.HTML("<div class='sw-muted'>这里仅进行问答和信息整理，不会自动生成综合报告；需要时点击下方按钮生成问诊报告。</div>")
                    inquiry_state = gr.State(empty_inquiry_state())
                    inquiry_status = gr.HTML(value=build_collected_html({}))
                    inquiry_bot = gr.Chatbot(label="问诊记录", height=360)
                    with gr.Row():
                        inquiry_input = gr.Textbox(
                            label="",
                            placeholder="可以说说最近最明显的身体反馈、作息、饮食或情绪状态...",
                            lines=2,
                            scale=4,
                        )
                        inquiry_send = gr.Button("发送", scale=1)
                    with gr.Row():
                        inquiry_generate = gr.Button("生成问诊报告", variant="primary")
                        inquiry_reset = gr.Button("重新问诊")
                    inquiry_report = gr.Markdown(value="*完成问答后，点击“生成问诊报告”。*")

                with gr.Column(visible=False) as pulse_page:
                    with gr.Row():
                        back_from_pulse = gr.Button("返回首页", scale=1)
                        gr.HTML("<div class='sw-page-title'>脉诊测试</div>")
                    gr.HTML("""
                    <div class="sw-card">
                      <div style="font-size:1.1rem;font-weight:700;color:#8a5b10;">功能开发中</div>
                      <div class="sw-muted" style="margin-top:8px;">当前先保留入口，后续可接入脉诊采集设备或手动记录表单。</div>
                    </div>
                    """)

                with gr.Column(visible=False) as overall_page:
                    with gr.Row():
                        back_from_overall = gr.Button("返回首页", scale=1)
                        gr.HTML("<div class='sw-page-title'>整体测试</div>")
                    gr.HTML("<div class='sw-muted'>沿用原完整流程：先上传/拍摄舌面图像，再进行问诊，最后生成综合报告。</div>")
                    with gr.Row():
                        with gr.Column(scale=1, min_width=280):
                            g_phone = gr.Textbox(
                                label="手机号（可选）",
                                placeholder="绑定后加载历史记录",
                                max_lines=1,
                            )
                            gr.HTML(build_face_overlay_html())
                            g_image = gr.Image(
                                label="舌面/面部图像",
                                type="pil",
                                height=240,
                            )
                            g_progress = gr.HTML(value=build_progress_html(agent.get_or_create_session()))
                            g_reset = gr.Button("重新问诊")

                        with gr.Column(scale=2):
                            g_chatbot = gr.Chatbot(label="问答记录", height=420)
                            with gr.Row():
                                g_input = gr.Textbox(
                                    label="",
                                    placeholder="描述近期身体反馈...",
                                    lines=2,
                                    scale=4,
                                )
                                g_send = gr.Button("发送", scale=1)

                        with gr.Column(scale=2):
                            g_report = gr.Markdown(value="*问答完成后，综合建议会显示在这里。*")

                    g_state = gr.State({})

                with gr.Column(visible=False) as device_page:
                    with gr.Row():
                        back_from_device = gr.Button("返回首页", scale=1)
                        gr.HTML("<div class='sw-page-title'>设备监管</div>")
                    gr.HTML("""
                    <div class="sw-card">
                      <div style="font-size:1.1rem;font-weight:700;color:#8a5b10;">设备监管功能开发中</div>
                      <div class="sw-muted" style="margin-top:8px;">当前先保留入口，后续可接入设备在线状态、采集记录、告警与维护信息。</div>
                    </div>
                    """)

                nav_outputs = [home_page, tongue_page, inquiry_page, pulse_page, overall_page, device_page]
                nav_tongue.click(fn=lambda: page_updates("tongue"), outputs=nav_outputs)
                nav_inquiry.click(fn=lambda: page_updates("inquiry"), outputs=nav_outputs)
                nav_pulse.click(fn=lambda: page_updates("pulse"), outputs=nav_outputs)
                nav_overall.click(fn=lambda: page_updates("overall"), outputs=nav_outputs)
                nav_device.click(fn=lambda: page_updates("device"), outputs=nav_outputs)
                for back_button in [back_from_tongue, back_from_inquiry, back_from_pulse, back_from_overall, back_from_device]:
                    back_button.click(fn=lambda: page_updates("home"), outputs=nav_outputs)

                tongue_generate.click(
                    fn=generate_tongue_report,
                    inputs=[tongue_image, tongue_camera_b64],
                    outputs=[tongue_report],
                )

                inquiry_send.click(
                    fn=inquiry_chat,
                    inputs=[inquiry_input, inquiry_bot, inquiry_state],
                    outputs=[inquiry_bot, inquiry_state, inquiry_status, inquiry_input],
                )
                inquiry_input.submit(
                    fn=inquiry_chat,
                    inputs=[inquiry_input, inquiry_bot, inquiry_state],
                    outputs=[inquiry_bot, inquiry_state, inquiry_status, inquiry_input],
                )
                inquiry_generate.click(
                    fn=generate_inquiry_report,
                    inputs=[inquiry_state],
                    outputs=[inquiry_report],
                )
                inquiry_reset.click(
                    fn=reset_inquiry,
                    outputs=[inquiry_bot, inquiry_state, inquiry_status, inquiry_report],
                )

                g_send.click(
                    fn=process_agent_message,
                    inputs=[g_input, g_phone, g_image, g_chatbot, g_state],
                    outputs=[g_chatbot, g_progress, g_report, g_state],
                ).then(fn=lambda: "", outputs=[g_input])

                g_input.submit(
                    fn=process_agent_message,
                    inputs=[g_input, g_phone, g_image, g_chatbot, g_state],
                    outputs=[g_chatbot, g_progress, g_report, g_state],
                ).then(fn=lambda: "", outputs=[g_input])

                g_reset.click(
                    fn=reset_agent,
                    inputs=[g_phone],
                    outputs=[g_chatbot, g_progress, g_report, g_state],
                )

    return interface
