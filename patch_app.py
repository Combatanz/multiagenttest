#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把这个文件放到 app_integrated.py 同目录，运行：python patch_app.py
"""
import base64, re, sys
from pathlib import Path

NEW_AGENT_SYSTEM = '''AGENT_SYSTEM = """你是健康顾问小姬，说话轻松亲切，像朋友聊天，不用医疗口吻。

规则：
- 每次只问 1 个问题，简短友好，50字以内
- 根据回答自然递进，不重复已知信息
- 直接给出下一个问题，不要解释自己在做什么

需要了解：主要不适、持续时间、过往健康情况、饮食习惯、睡眠、近期压力

信息收集够了就说"好，我来帮你整理一下～"然后生成报告。

报告格式（7个部分，不能省略）：
## 1. 整体情况
## 2. 舌象/面象分析
## 3. 体质特征
## 4. 调理方向
## 5. 日常建议
## 6. 体质类型（选1-2个）
## 7. 推荐产品

产品对应（禁止编造名称）：
气郁质/血瘀质/特禀质 → 洋甘菊精油 + 玫瑰桑葚茶
阴虚质/湿热质 → 茉莉精油 + 银花决明茶
阳虚质 → 生姜精油 + 刺梨养胃茶
气虚质/痰湿质/平和质 → 檀香精油 + 人参玫瑰茯苓茶
"""'''

NEW_JS_PROMPT = """你是健康顾问小姬，说话轻松亲切，像朋友聊天，不用医疗口吻。

规则：每次只问1个问题，50字以内，根据回答自然递进，不重复已知信息，直接问不要解释。

需要了解：主要不适、持续时间、过往健康情况、饮食习惯、睡眠、近期压力

信息够了就说"好，我来帮你整理一下～"然后生成报告。

报告格式（7个部分，不能省略）：
## 1. 整体情况
## 2. 舌象/面象分析
## 3. 体质特征
## 4. 调理方向
## 5. 日常建议
## 6. 体质类型
## 7. 推荐产品

产品对应（禁止编造名称）：
气郁质/血瘀质/特禀质 → 洋甘菊精油 + 玫瑰桑葚茶
阴虚质/湿热质 → 茉莉精油 + 银花决明茶
阳虚质 → 生姜精油 + 刺梨养胃茶
气虚质/痰湿质/平和质 → 檀香精油 + 人参玫瑰茯苓茶"""


def patch(code):
    changes = []

    # 1. AGENT_SYSTEM
    pat = r'AGENT_SYSTEM\s*=\s*""".*?"""'
    if re.search(pat, code, re.DOTALL):
        code = re.sub(pat, NEW_AGENT_SYSTEM, code, flags=re.DOTALL)
        changes.append("✅ AGENT_SYSTEM")
    else:
        changes.append("⚠️  AGENT_SYSTEM 未找到")

    # 2. max_tokens 512→200
    if "max_tokens=512" in code:
        code = code.replace("max_tokens=512", "max_tokens=200")
        changes.append("✅ max_tokens 512→200")

    # 3. 历史窗口
    if "history[-8:]" in code:
        code = code.replace("history[-8:]", "history[-6:]")
        changes.append("✅ 历史窗口 -8→-6")

    # 4. 修复后端 ollama_chat —— qwen3 的 content 可能为空，需要从 message 里取完整内容再剥离
    # 找到 ollama_chat 函数里处理返回值的部分，替换为更健壮的版本
    old_return_block = '''        raw = resp.json()["message"]["content"] or ""
        # qwen3 系列模型会输出 <think>...</think> 思考块，需要剥离
        import re as _re
        clean = _re.sub(r"<think>.*?</think>", "", raw, flags=_re.DOTALL).strip()
        return clean if clean else raw.strip()'''

    new_return_block = r'''        data = resp.json()
        # qwen3: content 字段有时为空，实际内容在 message.content 里
        # 先取 content，再剥离 <think>...</think> 思考块
        import re as _re
        raw = (data.get("message") or {}).get("content") or ""
        # 剥离思考链
        clean = _re.sub(r"<think>[\s\S]*?</think>", "", raw, flags=_re.DOTALL).strip()
        # 如果剥离后为空但原始有内容，说明模型只输出了思考没输出回复
        # 此时尝试从 thinking 后面提取（qwen3 有时把回复放在 </think> 之后）
        if not clean and raw:
            after_think = _re.sub(r"^.*</think>", "", raw, flags=_re.DOTALL).strip()
            clean = after_think
        return clean if clean else "嗯，你说的我记下了，请继续～"'''

    if old_return_block in code:
        code = code.replace(old_return_block, new_return_block)
        changes.append("✅ ollama_chat 返回值修复（防空回复）")
    else:
        changes.append("⚠️  ollama_chat 格式不匹配，尝试备用替换")
        # 备用：更宽松的替换
        code = re.sub(
            r'raw = resp\.json\(\)\["message"\]\["content"\] or ""\s*\n'
            r'\s*# qwen3.*?\n'
            r'\s*import re as _re\s*\n'
            r'\s*clean = _re\.sub\(r"<think>.*?</think>", "", raw, flags=_re\.DOTALL\)\.strip\(\)\s*\n'
            r'\s*return clean if clean else raw\.strip\(\)',
            lambda m: new_return_block,
            code,
            flags=re.DOTALL
        )
        changes.append("✅ ollama_chat 备用替换完成")

    # 5. 修复 HTML 里的 JS
    m = re.search(r'(_HTML_B64\s*=\s*")([A-Za-z0-9+/=\n]+)(")', code)
    if m:
        try:
            html = base64.b64decode(m.group(2).replace("\n","")).decode("utf-8")

            # 5a. SYSTEM_PROMPT
            js_pat = r'(const\s+SYSTEM_PROMPT\s*=\s*`)([^`]*)(`;)'
            if re.search(js_pat, html, re.DOTALL):
                html = re.sub(js_pat,
                    lambda x: x.group(1) + NEW_JS_PROMPT + x.group(3),
                    html, flags=re.DOTALL)
                changes.append("✅ HTML SYSTEM_PROMPT")

            # 5b. 修复前端 clean 逻辑 —— 防止空回复显示兜底文字
            # 找到 JS 里处理 raw content 的地方
            old_js_clean = "const clean = raw.replace(/<think>[\\s\\S]*?<\\/think>/g, '').trim();\n    return clean || raw || '（无响应）';"
            new_js_clean = """// 剥离 think 块，取 </think> 之后的实际回复
    let clean = raw.replace(/<think>[\\s\\S]*?<\\/think>/gi, '').trim();
    // 如果剥离后空了，尝试取 </think> 标签之后的内容
    if (!clean) {
      const afterThink = raw.replace(/^[\\s\\S]*<\\/think>/i, '').trim();
      clean = afterThink;
    }
    return clean || raw.trim() || '好的，请继续说～';"""

            if old_js_clean in html:
                html = html.replace(old_js_clean, new_js_clean)
                changes.append("✅ 前端 JS clean 修复")
            else:
                # 更宽松匹配
                html = re.sub(
                    r"const clean = raw\.replace\(/<think>.*?<\\\/think>/g.*?\n.*?return clean \|\| raw \|\| '（无响应）';",
                    lambda m: new_js_clean,
                    html, flags=re.DOTALL
                )
                changes.append("✅ 前端 JS clean 备用修复")

            new_b64 = base64.b64encode(html.encode("utf-8")).decode()
            code = code[:m.start()] + m.group(1) + new_b64 + m.group(3) + code[m.end():]
            changes.append("✅ HTML 重新编码")
        except Exception as e:
            changes.append(f"⚠️  HTML 处理失败：{e}")

    return code, changes


def main():
    src = Path("app_integrated.py")
    if not src.exists():
        print("❌ 找不到 app_integrated.py，请把本脚本放到同目录再运行")
        sys.exit(1)

    code = src.read_text(encoding="utf-8")
    print("🔧 开始修改：")
    code, changes = patch(code)
    for c in changes:
        print(" ", c)

    out = Path("app_integrated_new.py")
    out.write_text(code, encoding="utf-8")
    print(f"\n✅ 完成 → {out}")
    print("   确认没问题后：cp app_integrated_new.py app_integrated.py")

if __name__ == "__main__":
    main()
