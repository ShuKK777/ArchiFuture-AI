# Visual Thinking 检索系统集成指南

## 🎯 系统设计理念

本检索系统专为Visual Thinking (Anole)设计，支持：
- **上下文感知**：理解任务、输入描述和需求
- **智能查询生成**：通过GPT-4O或规则引擎生成结构化查询
- **多维度检索**：结合语义特征、建筑类型、风格等多个维度
- **丰富的返回信息**：不仅返回图像路径，还包含元数据和集成建议

## 📚 核心组件

### 1. VisualThinkingRetrievalSystem
主要的检索引擎，负责：
- 分析Visual Thinking提供的上下文
- 生成智能查询
- 执行多策略检索
- 返回丰富的结果信息

### 2. VisualThinkingTool
供Anole直接调用的工具接口，提供：
- 标准化的输入接口
- 布局建议生成
- 工具选择推荐

## 🔧 集成方式

### 在twgi-subgoal-anole-7b中使用

```python
# 导入检索工具
from visual_thinking_retrieval import create_visual_thinking_retrieval_tool

# 创建工具实例
retrieval_tool = create_visual_thinking_retrieval_tool()

# 在Visual Thinking的推理流程中调用
def process_empty_lot(input_image, user_requirements):
    # 1. 分析输入图像
    input_analysis = analyze_image(input_image)  # 您的图像分析函数
    
    # 2. 调用检索工具
    retrieval_results = retrieval_tool(
        task="integrate building into empty lot",
        input_description=input_analysis['description'],
        requirements=user_requirements,
        top_k=3
    )
    
    # 3. 选择最佳结果
    best_match = retrieval_results[0]
    
    # 4. 获取布局建议
    layout = best_match['layout_suggestions']
    
    # 5. 调度后续工具
    if layout['integration_method'] == 'AnyDoor':
        # 使用AnyDoor进行集成
        result = anydoor_integration(
            source_image=best_match['image_path'],
            target_image=input_image,
            placement=layout['placement'],
            scale=layout['scale_factor']
        )
    elif layout['integration_method'] == 'GLIGEN':
        # 使用GLIGEN进行布局控制
        result = gligen_layout(
            source_image=best_match['image_path'],
            target_image=input_image,
            layout_config=layout
        )
    
    return result
```

### 与GPT-4O协同工作

```python
# 使用GPT-4O增强上下文理解
def enhanced_retrieval_with_gpt(task_description, visual_context):
    # 构建详细的上下文
    context = {
        "task": task_description,
        "visual_analysis": visual_context,
        "project_requirements": {
            "style_preference": "modern",
            "environmental_constraints": "urban context",
            "functional_requirements": "office space"
        }
    }
    
    # 检索系统会自动调用GPT-4O分析上下文
    results = retrieval_tool(
        task=context["task"],
        input_description=json.dumps(context["visual_analysis"]),
        requirements=json.dumps(context["project_requirements"]),
        top_k=5
    )
    
    return results
```

## 📊 返回数据结构

```python
{
    "image_path": "/path/to/image.jpg",
    "img_id": "mob_001",
    "metadata": {
        "building_type": "office",
        "style": "Modern Office Building",
        "height_level": "high",
        "viewpoint": "eye_level",
        "scene_elements": "trees road",
        "roof_type": "flat"
    },
    "integration_hints": {
        "key_elements": ["facade", "entrance"],
        "scale_reference": "human",
        "placement": "background"
    },
    "layout_suggestions": {
        "placement": "background",
        "scale_factor": 1.2,
        "rotation": 0,
        "key_elements_to_extract": ["vegetation"],
        "integration_method": "AnyDoor"
    },
    "relevance_score": 0.95
}
```

## 🔄 完整工作流示例

```python
# 完整的Visual Thinking工作流
class VisualThinkingPipeline:
    def __init__(self):
        self.retrieval_tool = create_visual_thinking_retrieval_tool()
        self.critique_model = load_critique_model()  # twgi-critique-anole-7b
        
    def process_architectural_integration(self, empty_lot_image, requirements):
        # 1. 文本推理 - 生成检索需求
        text_features = self.generate_text_features(empty_lot_image, requirements)
        
        # 2. 智能检索
        candidates = self.retrieval_tool(
            task="architectural integration",
            input_description=self.describe_empty_lot(empty_lot_image),
            requirements=text_features,
            top_k=3
        )
        
        # 3. 批判分析 - 使用critique模型
        best_candidate = None
        best_score = 0
        
        for candidate in candidates:
            critique_result = self.critique_model.analyze_layout_compatibility(
                source=candidate['image_path'],
                target=empty_lot_image,
                metadata=candidate['metadata']
            )
            
            if critique_result['compatibility_score'] > best_score:
                best_score = critique_result['compatibility_score']
                best_candidate = candidate
        
        # 4. 关键元素提取
        if 'trees' in best_candidate['metadata']['scene_elements']:
            extracted_elements = self.extract_vegetation(best_candidate['image_path'])
        
        # 5. 集成
        final_result = self.integrate_images(
            source=best_candidate['image_path'],
            target=empty_lot_image,
            method=best_candidate['layout_suggestions']['integration_method'],
            layout=best_candidate['layout_suggestions']
        )
        
        # 6. 自我反思迭代
        critique_feedback = self.critique_model.evaluate_result(final_result)
        if critique_feedback['needs_improvement']:
            # 基于反馈调整参数重新集成
            final_result = self.refine_integration(
                final_result, 
                critique_feedback['suggestions']
            )
        
        return final_result
```

## 🎨 工具选择建议

基于检索结果的元数据，系统会推荐合适的工具：

| 场景 | 推荐工具 | 原因 |
|------|---------|------|
| 俯视图(aerial) | GLIGEN | 更好的布局控制 |
| 街景(eye_level) | AnyDoor | 自然的透视集成 |
| 有树木元素 | SAM/HQ-SAM | 精准分割植被 |
| 需要精确定位 | GroundingDINO | 对象检测和定位 |

## 🔍 调试和优化

### 启用详细日志
```python
# 查看检索过程的详细信息
import logging
logging.basicConfig(level=logging.DEBUG)

# 检索时会显示：
# - GPT生成的查询
# - 使用的过滤条件
# - 每个策略的结果
```

### 自定义上下文模板
```python
# 为特定任务定制上下文模板
retrieval_system = VisualThinkingRetrievalSystem()
retrieval_system.context_template = """
您的特定任务模板...
"""
```

## 📝 最佳实践

1. **提供详细的任务描述**：让系统更好地理解意图
2. **利用元数据过滤**：提高检索精度
3. **参考布局建议**：但根据实际情况调整
4. **结合critique模型**：验证检索结果的合理性
5. **迭代优化**：基于反馈不断改进

## 🚀 快速开始

```bash
# 测试检索系统
cd ArchiFuture/tools/retrieval/code
python visual_thinking_retrieval.py

# 在您的代码中使用
from visual_thinking_retrieval import create_visual_thinking_retrieval_tool
tool = create_visual_thinking_retrieval_tool()
results = tool(
    task="your task",
    input_description="your description",
    requirements="your requirements"
)
``` 