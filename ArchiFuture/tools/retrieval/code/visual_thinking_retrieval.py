#!/usr/bin/env python3
"""
Visual Thinking 专用检索系统
支持上下文理解、多维度检索和智能调度
"""
import json
import sys
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd

# 添加项目根目录
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from retrieval_tool import search_image
from optimized_retrieval import extract_semantic_features

# 尝试导入GPT-4O支持
try:
    import openai
    from ArchiFuture.config.api_keys import get_openai_key
    GPT_AVAILABLE = True
except:
    GPT_AVAILABLE = False

class VisualThinkingRetrievalSystem:
    """
    为Visual Thinking (Anole) 优化的检索系统
    支持：
    1. 上下文感知的查询理解
    2. 多维度检索（文本特征、尺寸、风格类别）
    3. 返回丰富的元数据供后续工具调用
    """
    
    def __init__(self, metadata_path: str = "../data/feat/feat_schema.xlsx"):
        """初始化检索系统"""
        self.metadata_path = metadata_path
        self.df = None
        self._load_metadata()
        
        # 定义Visual Thinking需要的上下文模板
        self.context_template = """
        As a Visual Thinking assistant for architectural image generation, analyze the following context:
        
        Task: {task}
        Input Image Description: {input_desc}
        Target Requirements: {requirements}
        
        Generate a structured query for image retrieval that includes:
        1. Primary visual features (materials, style, form)
        2. Building type and function
        3. Environmental context
        4. Scale and proportion hints
        5. Specific elements needed for integration
        
        Return as JSON:
        {{
            "semantic_query": "visual description",
            "filters": {{
                "building_type": "...",
                "style": "...",
                "height_level": "..."
            }},
            "integration_hints": {{
                "key_elements": ["element1", "element2"],
                "scale_reference": "human/car/tree",
                "placement": "foreground/background"
            }}
        }}
        """
    
    def _load_metadata(self):
        """加载图像元数据"""
        try:
            self.df = pd.read_excel(self.metadata_path)
            print(f"✅ 加载了 {len(self.df)} 条图像元数据")
        except Exception as e:
            print(f"⚠️  元数据加载失败: {e}")
            self.df = pd.DataFrame()
    
    def analyze_context_with_gpt(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        使用GPT-4O分析上下文并生成结构化查询
        
        Args:
            context: 包含任务、输入描述、需求等的上下文信息
            
        Returns:
            结构化的查询信息
        """
        if not GPT_AVAILABLE:
            return self.analyze_context_with_rules(context)
        
        try:
            openai.api_key = get_openai_key()
            
            prompt = self.context_template.format(
                task=context.get("task", "architectural integration"),
                input_desc=context.get("input_description", "empty lot"),
                requirements=context.get("requirements", "modern building")
            )
            
            response = openai.ChatCompletion.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert in architectural image analysis and retrieval."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"⚠️  GPT分析失败: {e}")
            return self.analyze_context_with_rules(context)
    
    def analyze_context_with_rules(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """基于规则的上下文分析（备用方案）"""
        # 提取关键信息
        task = context.get("task", "").lower()
        requirements = context.get("requirements", "").lower()
        
        # 智能解析
        result = {
            "semantic_query": "",
            "filters": {},
            "integration_hints": {}
        }
        
        # 基于任务类型调整查询策略
        if "integration" in task or "combine" in task:
            # 集成任务需要找到互补的元素
            result["integration_hints"]["placement"] = "foreground"
            
        if "layout" in task:
            # 布局任务需要考虑空间关系
            result["integration_hints"]["scale_reference"] = "human"
        
        # 从需求中提取特征
        visual_features = []
        
        # 建筑类型识别
        building_types = {
            "office": ["office", "commercial", "business"],
            "residential": ["house", "home", "residential", "apartment"],
            "retail": ["shop", "mall", "retail", "store"],
            "cultural": ["museum", "gallery", "cultural", "library"]
        }
        
        for btype, keywords in building_types.items():
            if any(kw in requirements for kw in keywords):
                result["filters"]["building_type"] = btype
                visual_features.append(btype)
                break
        
        # 风格识别
        if "modern" in requirements or "contemporary" in requirements:
            result["filters"]["style"] = "Modern Office Building"
            visual_features.append("modern")
        elif "traditional" in requirements:
            result["filters"]["style"] = "Chinese Traditional"
            visual_features.append("traditional")
        
        # 环境特征
        env_features = ["trees", "garden", "water", "road", "landscape"]
        for feature in env_features:
            if feature in requirements:
                visual_features.append(feature)
        
        # 关键元素提取
        key_elements = []
        element_keywords = ["entrance", "facade", "roof", "window", "door", "balcony"]
        for element in element_keywords:
            if element in requirements:
                key_elements.append(element)
        
        result["semantic_query"] = " ".join(visual_features)
        result["integration_hints"]["key_elements"] = key_elements
        
        return result
    
    def retrieve_for_visual_thinking(
        self, 
        context: Dict[str, Any],
        top_k: int = 5,
        return_metadata: bool = True
    ) -> List[Dict[str, Any]]:
        """
        为Visual Thinking执行智能检索
        
        Args:
            context: Visual Thinking提供的上下文信息
            top_k: 返回结果数量
            return_metadata: 是否返回完整元数据
            
        Returns:
            检索结果列表，每个结果包含路径和元数据
        """
        print("🧠 Visual Thinking 检索开始")
        print(f"📝 上下文: {json.dumps(context, ensure_ascii=False, indent=2)}")
        
        # 分析上下文
        query_info = self.analyze_context_with_gpt(context)
        
        print(f"🔍 生成的查询:")
        print(f"   语义: {query_info['semantic_query']}")
        print(f"   过滤: {query_info['filters']}")
        print(f"   集成提示: {query_info['integration_hints']}")
        
        # 执行基础检索
        results = []
        
                 # 策略1: 使用完整过滤
        if query_info['filters'] and self.df is not None:
            filtered_df = self.df.copy()
            for key, value in query_info['filters'].items():
                if key in filtered_df.columns:
                    filtered_df = filtered_df[filtered_df[key] == value]
            
            if len(filtered_df) > 0:
                # 基于语义相似度排序
                for _, row in filtered_df.head(top_k).iterrows():
                    result = self._create_result_entry(row, query_info)
                    results.append(result)
        
        # 策略2: 如果结果不足，使用语义检索补充
        if len(results) < top_k:
            semantic_result = search_image(query_info['semantic_query'])
            if semantic_result:
                # 查找对应的元数据
                filename = os.path.basename(semantic_result)
                img_id = os.path.splitext(filename)[0]
                
                if self.df is not None:
                    row = self.df[self.df['img_id'] == img_id]
                    if not row.empty:
                        result = self._create_result_entry(row.iloc[0], query_info)
                        if result not in results:
                            results.append(result)
        
        # 返回丰富的结果信息
        return results[:top_k]
    
    def _create_result_entry(self, row: pd.Series, query_info: Dict) -> Dict[str, Any]:
        """创建包含丰富信息的结果条目"""
        return {
            "image_path": f"../data/img/{row['img_id']}.jpg",
            "img_id": row['img_id'],
            "metadata": {
                "building_type": row.get('building_type', 'unknown'),
                "style": row.get('style', 'unknown'),
                "height_level": row.get('height_level', 'unknown'),
                "viewpoint": row.get('viewpoint', 'eye_level'),
                "scene_elements": row.get('scene_elements', ''),
                "roof_type": row.get('roof_type', 'unknown')
            },
            "integration_hints": query_info.get('integration_hints', {}),
            "relevance_score": 0.95  # 可以基于实际相似度计算
        }
    
    def get_layout_suggestions(self, selected_image: Dict, target_space: Dict) -> Dict[str, Any]:
        """
        为Visual Thinking提供布局建议
        
        Args:
            selected_image: 选中的图像信息
            target_space: 目标空间信息（如空地描述）
            
        Returns:
            布局建议
        """
        suggestions = {
            "placement": "center",
            "scale_factor": 1.0,
            "rotation": 0,
            "key_elements_to_extract": [],
            "integration_method": "AnyDoor"
        }
        
        # 基于建筑类型调整布局
        building_type = selected_image['metadata'].get('building_type', '')
        
        if building_type == 'office':
            suggestions["placement"] = "background"
            suggestions["scale_factor"] = 1.2
        elif building_type == 'villa':
            suggestions["placement"] = "center"
            suggestions["scale_factor"] = 0.8
            
        # 基于视角调整
        viewpoint = selected_image['metadata'].get('viewpoint', '')
        if viewpoint == 'aerial':
            suggestions["integration_method"] = "GLIGEN"  # 更适合俯视图布局
        
        # 识别关键元素
        scene_elements = selected_image['metadata'].get('scene_elements', '')
        if 'trees' in scene_elements:
            suggestions["key_elements_to_extract"].append("vegetation")
        if 'road' in scene_elements:
            suggestions["key_elements_to_extract"].append("infrastructure")
            
        return suggestions


class VisualThinkingTool:
    """
    供Visual Thinking直接调用的工具类
    """
    
    name = "architectural_image_retrieval"
    description = """
    Intelligent architectural image retrieval for Visual Thinking.
    
    This tool understands context and task requirements to find the most suitable
    architectural images for integration tasks. It returns not just image paths
    but also metadata and integration hints.
    """
    
    def __init__(self):
        self.retrieval_system = VisualThinkingRetrievalSystem()
        self.is_initialized = True
    
    def __call__(
        self, 
        task: str,
        input_description: str,
        requirements: str,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        执行智能检索
        
        Args:
            task: 任务描述（如"integrate modern office into empty lot"）
            input_description: 输入图像描述
            requirements: 具体需求
            top_k: 返回结果数量
            
        Returns:
            包含图像路径、元数据和集成建议的结果列表
        """
        context = {
            "task": task,
            "input_description": input_description,
            "requirements": requirements
        }
        
        results = self.retrieval_system.retrieve_for_visual_thinking(
            context, 
            top_k=top_k
        )
        
        # 为每个结果添加布局建议
        for result in results:
            layout = self.retrieval_system.get_layout_suggestions(
                result,
                {"description": input_description}
            )
            result["layout_suggestions"] = layout
        
        return results
    
    def forward(self, **kwargs) -> List[Dict[str, Any]]:
        """兼容transformers agents的forward方法"""
        return self(**kwargs)


# 便捷函数
def create_visual_thinking_retrieval_tool():
    """创建Visual Thinking检索工具实例"""
    return VisualThinkingTool()


if __name__ == "__main__":
    print("🧠 Visual Thinking 检索系统测试")
    print("=" * 60)
    
    # 创建工具
    tool = create_visual_thinking_retrieval_tool()
    
    # 模拟Visual Thinking的调用
    test_context = {
        "task": "integrate modern office building into empty urban lot",
        "input_description": "empty lot with surrounding urban context, trees on the left",
        "requirements": "need a modern glass office building with good street presence"
    }
    
    print("\n📋 测试场景:")
    print(json.dumps(test_context, ensure_ascii=False, indent=2))
    
    results = tool(
        task=test_context["task"],
        input_description=test_context["input_description"],
        requirements=test_context["requirements"],
        top_k=2
    )
    
    print(f"\n🎯 检索到 {len(results)} 个结果:\n")
    
    for i, result in enumerate(results, 1):
        print(f"结果 {i}:")
        print(f"  📍 图像: {result['img_id']}")
        print(f"  🏢 类型: {result['metadata']['building_type']}")
        print(f"  🎨 风格: {result['metadata']['style']}")
        print(f"  📐 布局建议: {result['layout_suggestions']['placement']}")
        print(f"  🔧 建议工具: {result['layout_suggestions']['integration_method']}")
        print(f"  🎯 关键元素: {result['layout_suggestions']['key_elements_to_extract']}")
        print() 