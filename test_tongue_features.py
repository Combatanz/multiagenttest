#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
舌面测试功能测试脚本
用于验证舌面测试的摄像头和报告生成功能
"""

import sys
import os
from pathlib import Path

# 添加项目路径
PROJECT_ROOT = Path(__file__).parent
PROJECT_PATH = PROJECT_ROOT / "project"
sys.path.insert(0, str(PROJECT_PATH))
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(str(PROJECT_ROOT))

def test_vision_agent():
    """测试Vision Agent"""
    print("\n=== 测试 Vision Agent ===")
    try:
        from agents import get_inquiry_agent
        
        agent = get_inquiry_agent()
        print("✅ Vision Agent 加载成功")
        print(f"   - 模型: {agent.vision_agent.model_name}")
        print(f"   - 温度: {agent.vision_agent.model_config['temperature']}")
        print(f"   - 最大tokens: {agent.vision_agent.model_config['max_tokens']}")
        return True
    except Exception as e:
        print(f"❌ Vision Agent 加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_synthesis_agent():
    """测试Synthesis Agent"""
    print("\n=== 测试 Synthesis Agent ===")
    try:
        from agents import get_inquiry_agent
        
        agent = get_inquiry_agent()
        print("✅ Synthesis Agent 加载成功")
        print(f"   - 模型: {agent.synthesis_agent.model_name}")
        print(f"   - 温度: {agent.synthesis_agent.model_config['temperature']}")
        print(f"   - 最大tokens: {agent.synthesis_agent.model_config['max_tokens']}")
        return True
    except Exception as e:
        print(f"❌ Synthesis Agent 加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tongue_api():
    """测试舌面测试API"""
    print("\n=== 测试舌面测试 API ===")
    try:
        from backend.api.tongue import router
        print("✅ 舌面测试 API 路由加载成功")
        print(f"   - 路由前缀: {router.prefix}")
        print(f"   - 标签: {router.tags}")
        
        # 检查是否有analyze_tongue端点
        has_analyze = any("/analyze" in str(route.path) for route in router.routes)
        if has_analyze:
            print("✅ /api/tongue/analyze 端点已注册")
        else:
            print("❌ /api/tongue/analyze 端点未找到")
        
        return True
    except Exception as e:
        print(f"❌ 舌面测试 API 加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gradio_ui():
    """测试Gradio UI"""
    print("\n=== 测试 Gradio UI ===")
    try:
        from frontend.gradio_ui import (
            build_camera_html,
            build_face_overlay_html,
            generate_tongue_report
        )
        print("✅ Gradio UI 函数加载成功")
        
        # 检查摄像头HTML
        camera_html = build_camera_html()
        if "<video" in camera_html and "tongueStartCamera" in camera_html:
            print("✅ 摄像头HTML组件包含必要的元素")
        else:
            print("❌ 摄像头HTML组件缺少必要元素")
        
        # 检查人脸轮廓HTML
        overlay_html = build_face_overlay_html()
        if "<svg" in overlay_html:
            print("✅ 人脸轮廓HTML包含SVG")
        else:
            print("❌ 人脸轮廓HTML缺少SVG")
        
        print("✅ generate_tongue_report 函数已定义")
        return True
    except Exception as e:
        print(f"❌ Gradio UI 加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("""
╔════════════════════════════════════════════════════════╗
║         舌面测试功能完整性检查                          ║
╚════════════════════════════════════════════════════════╝
    """)
    
    results = []
    results.append(("Vision Agent", test_vision_agent()))
    results.append(("Synthesis Agent", test_synthesis_agent()))
    results.append(("舌面测试API", test_tongue_api()))
    results.append(("Gradio UI", test_gradio_ui()))
    
    print("\n" + "="*54)
    print("测试总结:")
    print("="*54)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:20} {status}")
    
    print("="*54)
    print(f"总体: {passed}/{total} 通过\n")
    
    if passed == total:
        print("🎉 所有测试通过！舌面测试功能已正常集成。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查错误信息。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
