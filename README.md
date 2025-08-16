# ArchiFuture-AI

## 项目简介

ArchiFuture-AI 是一个基于人工智能的建筑设计辅助系统，专注于建筑图纸的智能生成、优化和评估。

## 主要功能

### 1. 建筑设计生成
- 基于文本描述生成建筑设计方案
- 支持多种建筑风格和类型
- 智能布局优化

### 2. 设计评估系统
- 美学评估
- 功能性评估
- 语义一致性评估
- 综合评分系统

### 3. 设计优化
- 基于评估结果的自动优化
- 迭代改进机制
- 多目标优化算法

### 4. 工具集成
- 检测工具 (Grounding DINO)
- 分割工具 (SAM)
- 图像生成 (Stable Diffusion)
- 图像编辑 (InstructPix2Pix)
- 视觉思考模型 (Visual Thinking)

## 项目结构

```
ArchiFuture/
├── config/                 # 配置文件
├── evaluation/            # 评估系统
│   ├── aesthetic/        # 美学评估
│   ├── functional/       # 功能评估
│   └── semantic/         # 语义评估
├── tools/                 # 统一工具集
│   ├── detection/        # 目标检测
│   │   └── grounding_dino/   # GroundingDINO检测工具
│   ├── editing/          # 图像编辑
│   │   ├── anydoor/          # AnyDoor编辑工具
│   │   └── instruct_pix2pix/ # InstructPix2Pix编辑工具
│   ├── generation/       # 图像生成
│   │   ├── boxdiff/          # BoxDiff生成工具
│   │   ├── diffusers/        # Stable Diffusion模型
│   │   └── llm_grounded/     # LLM-grounded生成工具
│   ├── optimization/     # 优化算法
│   │   ├── inpaint_anything/ # Inpaint-Anything修复工具
│   │   └── stable_diffusion_refiner/ # SD精化器
│   ├── retrieval/        # 检索系统
│   ├── segmentation/     # 图像分割
│   │   ├── controlnet_sd/    # ControlNet分割
│   │   └── sam/              # SAM分割模型
│   └── visual_thinking/  # 视觉思考
├── scripts/              # 脚本文件
└── reports/              # 实验报告
```

## 安装说明

### 环境要求
- Python 3.8+
- CUDA 11.0+
- PyTorch 1.10+

### 安装步骤

1. 克隆仓库
```bash
git clone https://github.com/ShuKK777/ArchiFuture-AI.git
cd ArchiFuture-AI
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 下载模型权重
由于模型文件较大，请从以下链接下载：
- [模型权重下载链接]（待补充）

## 使用方法

### 基础使用
```python
from ArchiFuture import ArchiFuturePipeline

# 初始化pipeline
pipeline = ArchiFuturePipeline()

# 生成建筑设计
result = pipeline.generate(
    prompt="现代风格的办公楼设计",
    style="modern",
    optimize=True
)
```

### 高级功能
详见 `scripts/` 目录下的示例脚本

### 工具使用
项目集成了多个AI工具，统一位于 `ArchiFuture/tools/` 目录：

#### 图像生成
- **LLM-grounded Diffusion**: `ArchiFuture/tools/generation/llm_grounded/`
- **BoxDiff**: `ArchiFuture/tools/generation/boxdiff/`
- **Stable Diffusion**: `ArchiFuture/tools/generation/diffusers/`

#### 图像编辑
- **AnyDoor**: `ArchiFuture/tools/editing/anydoor/`
- **InstructPix2Pix**: `ArchiFuture/tools/editing/instruct_pix2pix/`

#### 目标检测与分割
- **GroundingDINO**: `ArchiFuture/tools/detection/grounding_dino/`
- **SAM**: `ArchiFuture/tools/segmentation/sam/`

#### 图像优化
- **Inpaint-Anything**: `ArchiFuture/tools/optimization/inpaint_anything/`
- **SD Refiner**: `ArchiFuture/tools/optimization/stable_diffusion_refiner/`

## 实验结果

详细的实验结果和分析请参见 `reports/` 目录

## 贡献者

- ShuKK777
- zhenyuw16

## 许可证

本项目采用 MIT 许可证

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系我们

## 引用

如果您在研究中使用了本项目，请引用：
```
@misc{archifuture2024,
  title={ArchiFuture-AI: AI-Powered Architectural Design System},
  author={...},
  year={2024},
  url={https://github.com/ShuKK777/ArchiFuture-AI}
}
```