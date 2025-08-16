"""
质量评估工具模块 - 评估生成线稿的质量
"""

import cv2
import numpy as np
from typing import Dict, Tuple
from PIL import Image

class QualityEvaluator:
    """质量评估器类"""
    
    def __init__(self, config: Dict):
        """
        初始化质量评估器
        
        Args:
            config: 配置字典，包含质量评估阈值
        """
        self.config = config
        self.thresholds = config["quality_metrics"]
    
    def evaluate_edge_clarity(self, image: np.ndarray) -> float:
        """
        评估边缘清晰度
        
        Args:
            image: 输入图像
            
        Returns:
            清晰度评分 (0-1)
        """
        # 转换为灰度图
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
            
        # 计算梯度
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
        
        # 计算平均梯度强度
        mean_gradient = np.mean(gradient_magnitude)
        
        # 归一化评分
        score = min(mean_gradient / 100.0, 1.0)
        return score
    
    def evaluate_detail_preservation(
        self,
        original: np.ndarray,
        processed: np.ndarray
    ) -> float:
        """
        评估细节保留程度
        
        Args:
            original: 原始图像
            processed: 处理后图像
            
        Returns:
            细节保留评分 (0-1)
        """
        # 使用结构相似性(SSIM)评估
        score = cv2.compareSSIM(original, processed)
        return max(0, min(score, 1.0))
    
    def evaluate_background_cleanliness(self, image: np.ndarray) -> float:
        """
        评估背景清洁度
        
        Args:
            image: 输入图像
            
        Returns:
            背景清洁度评分 (0-1)
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
            
        # 使用OTSU阈值分割
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 计算背景区域的标准差
        background_mask = binary == 0
        if np.sum(background_mask) > 0:
            background_std = np.std(gray[background_mask])
            # 将标准差转换为评分
            score = 1.0 - min(background_std / 50.0, 1.0)
        else:
            score = 1.0
            
        return score
    
    def evaluate_structure_validity(self, image: np.ndarray) -> Dict[str, float]:
        """
        评估建筑结构的合理性
        
        Args:
            image: 输入图像
            
        Returns:
            包含多个结构评分的字典
        """
        # 检测直线
        edges = cv2.Canny(image, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, minLineLength=100, maxLineGap=10)
        
        scores = {
            "vertical_alignment": 0.0,
            "horizontal_alignment": 0.0,
            "perspective": 0.0
        }
        
        if lines is not None:
            angles = []
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.abs(np.arctan2(y2-y1, x2-x1) * 180.0 / np.pi)
                angles.append(angle)
            
            # 评估垂直线
            vertical_score = sum(1 for a in angles if abs(a-90) < 5) / len(angles)
            scores["vertical_alignment"] = vertical_score
            
            # 评估水平线
            horizontal_score = sum(1 for a in angles if abs(a) < 5) / len(angles)
            scores["horizontal_alignment"] = horizontal_score
            
            # 简单的透视评估
            scores["perspective"] = min(vertical_score + horizontal_score, 1.0)
        
        return scores
    
    def evaluate_all(
        self,
        original: np.ndarray,
        processed: np.ndarray
    ) -> Dict[str, float]:
        """
        执行完整的质量评估
        
        Args:
            original: 原始图像
            processed: 处理后图像
            
        Returns:
            包含所有评估指标的字典
        """
        edge_clarity = self.evaluate_edge_clarity(processed)
        detail_score = self.evaluate_detail_preservation(original, processed)
        background_score = self.evaluate_background_cleanliness(processed)
        structure_scores = self.evaluate_structure_validity(processed)
        
        # 计算综合评分
        overall_score = np.mean([
            edge_clarity,
            detail_score,
            background_score,
            structure_scores["vertical_alignment"],
            structure_scores["horizontal_alignment"]
        ])
        
        return {
            "edge_clarity": edge_clarity,
            "detail_preservation": detail_score,
            "background_cleanliness": background_score,
            **structure_scores,
            "overall_score": overall_score
        } 