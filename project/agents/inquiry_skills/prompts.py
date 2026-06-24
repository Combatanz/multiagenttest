# -*- coding: utf-8 -*-
"""
问诊 Agent 的提示词和配置
"""

# 系统级提示词（从文件加载）
def load_system_prompt() -> str:
    """加载系统提示词"""
    from pathlib import Path
    prompt_file = Path(__file__).parent.parent.parent / "prompts" / "system_prompt.txt"
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8")
    return ""


# 问诊 Agent 的增强提示词（注入动态信息）
def get_agent_system_prompt(collected_info: dict = None) -> str:
    """获取问诊 Agent 系统提示词"""
    base = load_system_prompt()

    if collected_info:
        info_block = "\n".join(
            f"- {k}：{v}" for k, v in collected_info.items()
        )
        base += f"\n\n【已收集信息】\n{info_block}"

    return base


# 生成报告时的增强提示词
def get_report_prompt(
    collected_info: dict,
    has_image: bool = False
) -> str:
    """获取生成报告的提示词"""
    base = load_system_prompt()

    info_block = "\n".join(
        f"- {k}：{v}" for k, v in collected_info.items()
    )

    sys_msg = (
        base +
        f"\n\n【本次问答收集信息】\n{info_block}\n\n现在请根据以上问答信息"
    )

    if has_image:
        sys_msg += "以及上传的舌/面图像观察结果，"

    sys_msg += (
        "生成完整的体质状态与调理建议。必须包含全部7个章节，不得省略。"
        "不要出现诊断、治疗、病因、疾病、检查、医院、处方、药物等医疗化词语。"
    )

    return sys_msg
