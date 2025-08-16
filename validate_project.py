#!/usr/bin/env python3
"""
项目完整性验证脚本
检查清理后的项目结构和文件是否完整
"""

import os
import sys
import json
from pathlib import Path

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - 文件不存在")
        return False

def check_directory_exists(dirpath, description):
    """检查目录是否存在"""
    if os.path.isdir(dirpath):
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"❌ {description}: {dirpath} - 目录不存在")
        return False

def check_import(module_path, module_name):
    """检查Python模块导入"""
    try:
        sys.path.insert(0, module_path)
        __import__(module_name)
        print(f"✅ 模块导入成功: {module_name}")
        sys.path.remove(module_path)
        return True
    except Exception as e:
        print(f"❌ 模块导入失败: {module_name} - {str(e)}")
        if module_path in sys.path:
            sys.path.remove(module_path)
        return False

def main():
    print("=" * 60)
    print("GenArtist 项目完整性验证")
    print("=" * 60)
    
    success_count = 0
    total_checks = 0
    
    # 检查主要目录结构
    print("\n📁 检查目录结构:")
    directories = [
        ("ArchiFuture", "主项目目录"),
        ("ArchiFuture/tools", "工具集目录"),
        ("ArchiFuture/tools/detection/grounding_dino", "GroundingDINO检测工具"),
        ("ArchiFuture/tools/editing/anydoor", "AnyDoor编辑工具"),
        ("ArchiFuture/tools/editing/instruct_pix2pix", "InstructPix2Pix编辑工具"),
        ("ArchiFuture/tools/generation/boxdiff", "BoxDiff生成工具"),
        ("ArchiFuture/tools/generation/llm_grounded", "LLM-grounded生成工具"),
        ("ArchiFuture/tools/optimization/inpaint_anything", "Inpaint-Anything修复工具"),
        ("ArchiFuture/tools/segmentation/sam", "SAM分割工具"),
        ("ArchiFuture/tools/visual_thinking", "视觉思考工具"),
    ]
    
    for dirpath, description in directories:
        if check_directory_exists(dirpath, description):
            success_count += 1
        total_checks += 1
    
    # 检查重要的模型文件
    print("\n🤖 检查模型文件:")
    model_files = [
        ("ArchiFuture/tools/detection/grounding_dino/weights/groundingdino_swint_ogc.pth", "GroundingDINO权重"),
        ("ArchiFuture/tools/editing/anydoor/path/dinov2_vitg14_pretrain.pth", "DINOv2预训练权重"),
        ("ArchiFuture/tools/editing/anydoor/path/epoch=1-step=8687.ckpt", "AnyDoor模型"),
        ("ArchiFuture/tools/editing/instruct_pix2pix/MagicBrush-epoch-000168.ckpt", "InstructPix2Pix模型"),
        ("ArchiFuture/tools/editing/anydoor/iseg/coarse_mask_refine.pth", "分割细化模型"),
    ]
    
    for filepath, description in model_files:
        if check_file_exists(filepath, description):
            success_count += 1
        total_checks += 1
    
    # 检查配置文件
    print("\n⚙️ 检查配置文件:")
    config_files = [
        ("ArchiFuture/tools/detection/grounding_dino/groundingdino/config/GroundingDINO_SwinT_OGC.py", "GroundingDINO配置"),
        ("ArchiFuture/tools/editing/anydoor/configs/inference.yaml", "AnyDoor推理配置"),
        ("ArchiFuture/tools/editing/instruct_pix2pix/configs/generate.yaml", "InstructPix2Pix配置"),
    ]
    
    for filepath, description in config_files:
        if check_file_exists(filepath, description):
            success_count += 1
        total_checks += 1
    
    # 检查主要Python文件
    print("\n🐍 检查Python文件:")
    python_files = [
        ("agent_tool.py", "主代理工具"),
        ("agent_tool_aux.py", "辅助工具"),
        ("agent_tool_edit.py", "编辑工具"),
        ("agent_tool_generate.py", "生成工具"),
        ("cleanup_report.md", "清理报告"),
    ]
    
    for filepath, description in python_files:
        if check_file_exists(filepath, description):
            success_count += 1
        total_checks += 1
    
    # 检查是否有遗留的旧目录
    print("\n🗑️ 检查是否有遗留的旧目录:")
    old_directories = [
        "AnyDoor", "BoxDiff", "GroundingDINO", 
        "Inpaint-Anything", "instruct-pix2pix", "LLM-groundedDiffusion"
    ]
    
    for old_dir in old_directories:
        if os.path.exists(old_dir):
            if os.path.islink(old_dir):
                print(f"ℹ️ 符号链接存在: {old_dir} -> {os.readlink(old_dir)}")
            else:
                print(f"⚠️ 旧目录仍然存在: {old_dir}")
        else:
            print(f"✅ 旧目录已清理: {old_dir}")
            success_count += 1
        total_checks += 1
    
    # 总结
    print("\n" + "=" * 60)
    print(f"验证完成: {success_count}/{total_checks} 项检查通过")
    
    if success_count == total_checks:
        print("🎉 项目结构完整，所有检查都通过了！")
        return 0
    else:
        print("⚠️ 发现一些问题，请检查上述失败的项目。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
