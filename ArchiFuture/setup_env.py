#!/usr/bin/env python3
"""
环境配置脚本 - 安全地设置API密钥
"""
import os
import sys
from pathlib import Path

def setup_api_keys():
    """设置API密钥的交互式脚本"""
    print("🔐 API密钥配置向导")
    print("=" * 50)
    print("⚠️  重要安全提示：")
    print("1. 不要将API密钥提交到Git仓库")
    print("2. 使用环境变量而非硬编码")
    print("3. 定期轮换API密钥")
    print("=" * 50)
    
    # 创建.env文件
    env_file = Path(__file__).parent / '.env'
    
    if env_file.exists():
        overwrite = input("\n.env文件已存在，是否覆盖？(y/N): ")
        if overwrite.lower() != 'y':
            print("取消操作")
            return
    
    # 收集API密钥
    openai_key = input("\n请输入OpenAI API密钥 (或按Enter跳过): ").strip()
    
    # 写入.env文件
    with open(env_file, 'w') as f:
        f.write("# API Keys Configuration\n")
        f.write("# 此文件包含敏感信息，请勿提交到版本控制\n\n")
        
        if openai_key:
            f.write(f"OPENAI_API_KEY={openai_key}\n")
        else:
            f.write("# OPENAI_API_KEY=your-key-here\n")
        
        f.write("OPENAI_MODEL=gpt-4-turbo-preview\n")
        f.write("\n# 其他API配置\n")
        f.write("# HUGGINGFACE_TOKEN=\n")
        f.write("# ANTHROPIC_API_KEY=\n")
    
    # 添加到.gitignore
    gitignore_path = Path(__file__).parent / '.gitignore'
    if gitignore_path.exists():
        with open(gitignore_path, 'r') as f:
            content = f.read()
        if '.env' not in content:
            with open(gitignore_path, 'a') as f:
                f.write("\n# API密钥文件\n.env\n")
    
    print(f"\n✅ 配置已保存到: {env_file}")
    print("📝 请确保.env已添加到.gitignore")
    
    # 设置环境变量（仅当前会话）
    if openai_key:
        os.environ['OPENAI_API_KEY'] = openai_key
        print("✅ 环境变量已设置（仅当前会话）")
    
    print("\n使用方法：")
    print("1. Python代码中: from ArchiFuture.config.api_keys import get_openai_key")
    print("2. 或者使用python-dotenv加载.env文件")

if __name__ == "__main__":
    setup_api_keys() 