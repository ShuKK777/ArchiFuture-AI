"""
API密钥配置文件
注意：生产环境中应使用环境变量而非硬编码
"""
import os

# OpenAI API配置
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your-api-key-here')

# 其他API配置（预留）
HUGGINGFACE_TOKEN = os.getenv('HUGGINGFACE_TOKEN', '')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')

# API端点配置
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')

# 获取API密钥的辅助函数
def get_openai_key():
    """获取OpenAI API密钥"""
    if OPENAI_API_KEY == 'your-api-key-here':
        raise ValueError("请设置OPENAI_API_KEY环境变量或更新配置文件")
    return OPENAI_API_KEY 