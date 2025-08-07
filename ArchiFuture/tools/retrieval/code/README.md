# 🔍 图像检索系统 (Image Retrieval System)

基于OpenCLIP的跨模态图像-文本检索系统，支持通过自然语言查询建筑图像。

## 📋 主要文件

- `config.py` - 配置文件
- `build.py` - 提取图像特征
- `retrieval_tool.py` - 核心检索工具类
- `cli_test.py` - 命令行测试接口
- `main.py` - FastAPI服务部署 (可选)

## 🚀 快速开始

### 1. 环境配置

```bash
conda create -n text-image-search python=3.12
conda activate text-image-search
pip install -r requirements.txt
```

### 2. 提取图像特征 (首次运行)

```bash
python build.py
```

### 3. 使用方法

#### 方法1: 命令行测试

```bash
# 交互模式
python cli_test.py

# 单次查询
python cli_test.py "modern office building"
```

#### 方法2: Python调用

```python
from retrieval_tool import search_image

# 简单搜索
result = search_image("modern office building with trees")
print(result)  # 输出图像绝对路径

# 带过滤条件
result = search_image(
    "high building", 
    filters={"building_type": "office", "height_level": "high"}
)
```

#### 方法3: Visual Thinking集成

```python
from retrieval_tool import ImageRetrievalTool

# 创建工具实例
tool = ImageRetrievalTool()

# Function call调用
result = tool("modern office building", top_k=1)
```

## 📊 数据结构

- 图像文件位于: `../data/img/`
- 元数据文件: `../data/feat/feat_schema.xlsx`
- 支持的过滤条件:
  - `building_type`: office, residential, commercial, industrial
  - `height_level`: high, medium, low
  - `style`: modern, traditional, classical
  - `viewpoint`: eye_level, aerial, oblique

## 💡 示例

```python
# 搜索现代高层办公楼
result = search_image("modern high rise office building")

# 搜索带庭院的传统建筑
result = search_image(
    "traditional architecture with courtyard",
    filters={"style": "traditional"}
)
```

## ⚠️ 注意事项

1. 首次使用前必须运行 `build.py` 生成特征文件
2. 模型文件 `epoch_60.pt` 需要放在 `../model/` 目录下
3. 图像文件需要放在 `../data/img/` 目录下
