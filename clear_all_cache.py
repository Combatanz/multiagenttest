#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
彻底清除所有缓存 - 包括Python模块缓存、Gradio缓存等
"""
import os
import sys
import shutil
from pathlib import Path

print("🔥 开始彻底清除所有缓存...")
print("=" * 60)

# 清除目标
targets = [
    Path.home() / ".cache" / "gradio",
    Path.home() / ".gradio_cached_examples",
    Path.home() / ".gradio",
    Path(__file__).parent / "project" / ".gradio",
    Path(__file__).parent / "project" / "__pycache__",
    Path(__file__).parent / "project" / "frontend" / "__pycache__",
    Path(__file__).parent / "project" / "backend" / "__pycache__",
    Path(__file__).parent / "project" / "agents" / "__pycache__",
    Path(__file__).parent / "project" / "config" / "__pycache__",
]

removed_count = 0
for target in targets:
    if target.exists():
        try:
            if target.is_dir():
                shutil.rmtree(target)
                print(f"✓ 已删除目录: {target}")
            else:
                target.unlink()
                print(f"✓ 已删除文件: {target}")
            removed_count += 1
        except Exception as e:
            print(f"✗ 删除失败: {target} - {e}")

# 清除.pyc文件
print("\n正在清除 .pyc 文件...")
for root, dirs, files in os.walk(Path(__file__).parent / "project"):
    for file in files:
        if file.endswith(".pyc"):
            pyc_path = Path(root) / file
            try:
                pyc_path.unlink()
                print(f"✓ 已删除: {pyc_path}")
                removed_count += 1
            except:
                pass

print("\n" + "=" * 60)
print(f"✓ 总共清除 {removed_count} 个缓存文件/目录")
print("=" * 60)
print("\n✅ 缓存清除完成！现在运行: python project/main.py")
