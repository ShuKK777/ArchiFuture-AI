#!/usr/bin/env python3
import os
import torch
import open_clip
import pandas as pd
import json
from config import model_name, pretrained, feat_schema_path, image_root

# 简化的Tool基类
class Tool:
    def __init__(self):
        self.is_initialized = False

class ImageRetrievalTool(Tool):
    """图像检索工具 - 支持function call和命令行"""
    
    name = "image_retrieval"
    description = "Search for similar images based on text description"
    
    def __init__(self):
        super().__init__()
        self._model = None
        self._tokenizer = None
        self._image_paths = None
        self._image_embed = None
        self._df = None
    
    def setup(self):
        """初始化模型和数据"""
        if self.is_initialized:
            return
            
        # 检查特征文件
        if not os.path.exists("image_embed.pt"):
            raise FileNotFoundError("请先运行: python build.py")
        
        # 加载模型
        self._model, _, _ = open_clip.create_model_and_transforms(model_name, pretrained=pretrained)
        self._model.eval()
        self._tokenizer = open_clip.get_tokenizer(model_name)
        
        # 加载数据
        image_embed = torch.load("image_embed.pt", map_location='cpu')
        self._image_paths = image_embed["image_paths"]
        self._image_embed = image_embed["image_embed"]
        self._df = pd.read_excel(feat_schema_path)
        
        self.is_initialized = True
    
    @torch.no_grad()
    def _search(self, query: str, top_k: int = 1, filters: dict = None):
        """执行搜索"""
        # 文本编码
        text = self._tokenizer([query])
        text_features = self._model.encode_text(text, normalize=False)
        text_features /= text_features.norm(dim=-1, keepdim=True)
        
        # 相似度计算
        similarities = (text_features @ self._image_embed.T).squeeze()
        scores, indices = similarities.sort(descending=True)
        
        # 获取结果
        results = []
        for i in range(min(top_k, len(indices))):
            img_path = self._image_paths[indices[i]]
            score = scores[i].item()
            img_name = os.path.basename(img_path)
            results.append((img_path, img_name, score))
        
        # 应用过滤（可选）
        if filters:
            tmp_df = self._df.copy()
            for k, v in filters.items():
                if k in tmp_df.columns:
                    tmp_df = tmp_df[tmp_df[k] == v]
            valid_names = set(tmp_df["img_id"].tolist())
            results = [(path, name, score) for path, name, score in results 
                      if os.path.splitext(name)[0] in valid_names]
        
        return results[:top_k]
    
    def __call__(self, query: str, top_k: int = 1, filters: str = None):
        """主调用接口"""
        self.setup()
        
        # 解析过滤条件
        filters_dict = None
        if filters:
            try:
                filters_dict = json.loads(filters) if isinstance(filters, str) else filters
            except:
                pass
        
        results = self._search(query, top_k, filters_dict)
        return os.path.abspath(results[0][0]) if results else None

# 全局实例
_tool = ImageRetrievalTool()

def search_image(query: str, top_k: int = 1, filters: dict = None):
    """简化的搜索接口"""
    return _tool(query, top_k, json.dumps(filters) if filters else None) 