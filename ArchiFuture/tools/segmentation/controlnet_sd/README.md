# ControlNet + SD 线稿提取模块

该模块使用ControlNet和Stable Diffusion模型来处理和增强建筑线稿，特别针对白底建筑线稿的处理需求进行了优化。

## 功能特点

- 智能白底去除
- 边缘检测优化
- 噪声清理
- 多种建筑风格支持
- 批量处理能力
- 质量评估系统

## 安装要求

### 系统要求
- CUDA兼容的GPU (>= 6GB VRAM)
- Python >= 3.8
- CUDA >= 11.4

### 安装依赖
```bash
pip install -r requirements.txt
```

## 快速开始

### 基本用法
```python
from controlnet_sd import ControlNetExtractor, PreProcessor
import json

# 加载配置
with open("config.json", "r") as f:
    config = json.load(f)

# 初始化处理器
preprocessor = PreProcessor(config)
extractor = ControlNetExtractor(config)

# 处理单张图像
image_path = "path/to/your/sketch.png"
processed = preprocessor.process(image_path)
result = extractor.process_sketch(
    processed["final"],
    style="modern",
    quality_level="standard"
)

# 保存结果
result["image"].save("enhanced_sketch.png")
```

### 批量处理
```python
image_paths = ["sketch1.png", "sketch2.png", "sketch3.png"]
results = extractor.batch_process(
    image_paths,
    style="modern",
    quality_level="high",
    batch_size=4
)
```

## 配置说明

配置文件(`config.json`)包含以下主要部分：

1. 模型配置
```json
{
  "models": {
    "controlnet_canny": {
      "model_path": "path/to/model",
      "version": "v1.1"
    },
    "stable_diffusion": {
      "model_path": "path/to/model",
      "version": "v1.5"
    }
  }
}
```

2. 预处理参数
```json
{
  "preprocessing": {
    "white_bg": {
      "threshold": 240,
      "adaptive": true
    },
    "edge_detection": {
      "method": "canny",
      "low_threshold": 50,
      "high_threshold": 150
    }
  }
}
```

3. 生成参数
```json
{
  "generation": {
    "guidance_scale": 7.5,
    "num_inference_steps": 30,
    "controlnet_conditioning_scale": 0.8
  }
}
```

## 质量评估

模块包含完整的质量评估系统，评估指标包括：

- 边缘清晰度
- 细节保真度
- 风格一致性
- 背景清洁度
- 结构合理性

## 与其他工具的集成

### 与SAM的协同
```python
from segmentation.sam import SAMSegmenter
from controlnet_sd import ControlNetExtractor

# 使用SAM进行初步分割
sam_result = sam_segmenter.segment(image)

# 将SAM结果传递给ControlNet处理
enhanced = extractor.process_sketch(sam_result)
```

### 与后续工具的对接
```python
# 输出格式兼容GroundingDINO
result = extractor.process_sketch(
    sketch,
    output_format="dino_compatible"
)

# 为AnyDoor准备输入
result = extractor.process_sketch(
    sketch,
    output_format="anydoor_compatible"
)
```

## 性能优化

- 使用torch.compile加速推理
- 批处理优化
- 显存管理
- CPU卸载

## 错误处理

模块实现了完整的错误处理机制：

- 输入验证
- 异常捕获
- 降级处理
- 日志记录

## 调试功能

### 可视化工具
```python
from controlnet_sd.utils.visualization import visualize_process

# 显示处理过程
visualize_process(
    original_image,
    processed_results,
    save_path="debug_visualization.png"
)
```

### 质量监控
```python
from controlnet_sd.utils.quality_metrics import QualityEvaluator

evaluator = QualityEvaluator(config)
scores = evaluator.evaluate_all(original, processed)
print(f"Overall Quality Score: {scores['overall_score']}")
```

## 许可证

Apache License 2.0

## 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 常见问题

Q: 如何处理超大图像？
A: 使用分块处理策略，见文档"大图处理"章节。

Q: 如何调整生成风格？
A: 在config.json中修改style配置，或在API调用时指定style参数。

## 更新日志

### v0.1.0
- 初始版本发布
- 基本功能实现
- 质量评估系统
- SAM集成支持 