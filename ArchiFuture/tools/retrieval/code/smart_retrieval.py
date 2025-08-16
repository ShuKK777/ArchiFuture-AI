#!/usr/bin/env python3
"""
智能图像检索模块 - 结合GPT/Visual Thinking进行查询理解和过滤
"""
import json
import re
import sys
import os
from typing import Dict, Optional, Tuple
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from retrieval_tool import search_image

try:
    import openai
    from ArchiFuture.config.api_keys import get_openai_key, OPENAI_MODEL
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI API未配置，将使用规则匹配模式")

# 元数据字段的有效值（从数据集中提取）
VALID_FILTERS = {
    "building_type": ["courtyard_house", "office", "modern_abstract", "mall", 
                      "villa", "factory", "bungalow", "apartment", "tower", 
                      "hotel", "castle", "other"],
    "height_level": ["high", "low", "medium", "Skyscraper"],
    "style": ["Chinese Traditional", "Modern Office Building", "Residential", 
              "Mixed-use", "Resort", "Modern Hotel", "Industrial", "Nordic"],
    "roof_type": ["flat", "sloped", "chinese_traditional", "unknown", "spire"],
    "viewpoint": ["eye_level", "aerial", "oblique", "façade"]
}

def parse_query_with_gpt(query: str) -> Tuple[str, Dict[str, str]]:
    """
    使用GPT API解析查询
    """
    if not OPENAI_AVAILABLE:
        return parse_query_with_rules(query)
    
    try:
        # 设置API密钥
        openai.api_key = get_openai_key()
        
        # 构建提示词
        prompt = f"""
Analyze this architectural image search query and extract:
1. A refined semantic query for visual similarity search
2. Structured filters based on the available options

Query: "{query}"

Available filters:
- building_type: {json.dumps(VALID_FILTERS['building_type'])}
- height_level: {json.dumps(VALID_FILTERS['height_level'])}
- style: {json.dumps(VALID_FILTERS['style'])}
- viewpoint: {json.dumps(VALID_FILTERS['viewpoint'])}

Return a JSON object with:
{{
    "semantic_query": "visual description for similarity search",
    "filters": {{
        "building_type": "value",
        "height_level": "value"
    }}
}}

Only include filters that are explicitly mentioned or strongly implied in the query.
The semantic_query should focus on visual features like materials, colors, architectural elements.
"""

        # 调用GPT API
        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are an architectural image retrieval assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=200
        )
        
        # 解析响应
        result_text = response.choices[0].message.content
        result = json.loads(result_text)
        
        semantic_query = result.get("semantic_query", query)
        filters = result.get("filters", {})
        
        # 验证过滤器值
        validated_filters = {}
        for key, value in filters.items():
            if key in VALID_FILTERS and value in VALID_FILTERS[key]:
                validated_filters[key] = value
        
        return semantic_query, validated_filters
        
    except Exception as e:
        print(f"⚠️  GPT API调用失败: {e}")
        print("   回退到规则匹配模式")
        return parse_query_with_rules(query)

def parse_query_with_rules(query: str) -> Tuple[str, Dict[str, str]]:
    """
    使用规则解析查询（备用方案）
    """
    filters = {}
    semantic_parts = []
    query_lower = query.lower()
    
    # 检测建筑类型
    for btype in VALID_FILTERS["building_type"]:
        if btype.replace("_", " ") in query_lower:
            filters["building_type"] = btype
            break
    
    # 检测高度
    if any(word in query_lower for word in ["high", "tall", "skyscraper", "tower"]):
        filters["height_level"] = "high"
    elif any(word in query_lower for word in ["low", "single"]):
        filters["height_level"] = "low"
    elif "medium" in query_lower:
        filters["height_level"] = "medium"
    
    # 检测风格
    if "chinese" in query_lower or "traditional" in query_lower:
        filters["style"] = "Chinese Traditional"
    elif "modern" in query_lower and "office" in query_lower:
        filters["style"] = "Modern Office Building"
    elif "residential" in query_lower:
        filters["style"] = "Residential"
    
    # 检测视角
    if "aerial" in query_lower or "bird" in query_lower:
        filters["viewpoint"] = "aerial"
    elif "eye level" in query_lower or "street" in query_lower:
        filters["viewpoint"] = "eye_level"
    elif "oblique" in query_lower or "angle" in query_lower:
        filters["viewpoint"] = "oblique"
    
    # 提取视觉描述词
    visual_keywords = ["modern", "traditional", "glass", "concrete", "wooden", 
                      "trees", "garden", "road", "urban", "rural", "water",
                      "green", "sustainable", "contemporary", "classic"]
    for keyword in visual_keywords:
        if keyword in query_lower:
            semantic_parts.append(keyword)
    
    semantic_query = " ".join(semantic_parts) if semantic_parts else query
    
    return semantic_query, filters

def smart_search(query: str, use_gpt: bool = True) -> Optional[str]:
    """
    智能搜索：结合GPT理解和精确过滤
    """
    if use_gpt and OPENAI_AVAILABLE:
        semantic_query, filters = parse_query_with_gpt(query)
        print(f"🤖 GPT解析结果:")
    else:
        semantic_query, filters = parse_query_with_rules(query)
        print(f"📝 规则解析结果:")
    
    print(f"   语义查询: {semantic_query}")
    print(f"   过滤条件: {filters}")
    
    # 执行检索
    result = search_image(semantic_query, filters=filters)
    return result

# 与Visual Thinking集成的工具类
class SmartImageRetrievalTool:
    """增强版检索工具，支持GPT智能过滤"""
    
    name = "smart_image_retrieval"
    description = "Intelligent image retrieval with GPT-powered query understanding"
    
    def __init__(self):
        self.use_gpt = OPENAI_AVAILABLE
    
    def __call__(self, query: str, use_gpt: Optional[bool] = None):
        """
        执行智能检索
        
        Args:
            query: 用户查询
            use_gpt: 是否使用GPT（默认自动检测）
        """
        if use_gpt is None:
            use_gpt = self.use_gpt
        return smart_search(query, use_gpt=use_gpt)

if __name__ == "__main__":
    # 测试示例
    print("=== 🤖 智能图像检索测试 ===\n")
    
    # 检查API配置
    if OPENAI_AVAILABLE:
        try:
            key = get_openai_key()
            print("✅ OpenAI API已配置")
            print(f"   模型: {OPENAI_MODEL}")
        except:
            print("⚠️  OpenAI API密钥未设置")
            print("   运行: python ArchiFuture/setup_env.py 来配置")
            OPENAI_AVAILABLE = False
    
    print("\n" + "=" * 50 + "\n")
    
    test_queries = [
        "I need a tall modern office building with glass facade",
        "Show me traditional Chinese courtyard houses with garden",
        "Find aerial view of shopping mall with parking area",
        "Low residential villa with swimming pool"
    ]
    
    for query in test_queries:
        print(f"\n📍 原始查询: {query}")
        result = smart_search(query, use_gpt=OPENAI_AVAILABLE)
        if result:
            print(f"🎯 检索结果: {result.split('/')[-1]}")
        else:
            print("❌ 未找到匹配结果")
        print("-" * 50) 