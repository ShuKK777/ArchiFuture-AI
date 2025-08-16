"""
预处理模块 - 处理输入线稿图像

主要功能:
1. 智能白底去除
2. 边缘检测优化
3. 噪声清理
4. 尺寸标准化
"""

import cv2
import numpy as np
from typing import Dict, Tuple, Optional
import torch
from PIL import Image

class PreProcessor:
    """预处理器类，处理输入线稿"""
    
    def __init__(self, config: Dict):
        """
        初始化预处理器
        
        Args:
            config: 配置字典，包含预处理参数
        """
        self.config = config
        self.white_bg_config = config["preprocessing"]["white_bg"]
        self.edge_config = config["preprocessing"]["edge_detection"]
        self.denoise_config = config["preprocessing"]["denoising"]

    def remove_white_background(self, image: np.ndarray) -> np.ndarray:
        """
        智能白底去除
        
        Args:
            image: 输入图像
            
        Returns:
            处理后的图像
        """
        if self.white_bg_config["adaptive"]:
            thresh = cv2.adaptiveThreshold(
                cv2.cvtColor(image, cv2.COLOR_BGR2GRAY),
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11,
                2
            )
        else:
            _, thresh = cv2.threshold(
                cv2.cvtColor(image, cv2.COLOR_BGR2GRAY),
                self.white_bg_config["threshold"],
                255,
                cv2.THRESH_BINARY
            )
        
        mask = cv2.bitwise_not(thresh)
        result = cv2.bitwise_and(image, image, mask=mask)
        return result

    def detect_edges(self, image: np.ndarray) -> np.ndarray:
        """
        优化的边缘检测
        
        Args:
            image: 输入图像
            
        Returns:
            边缘图
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        edges = cv2.Canny(
            blurred,
            self.edge_config["low_threshold"],
            self.edge_config["high_threshold"]
        )
        
        # 使用形态学操作优化边缘
        kernel = np.ones((2,2), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        edges = cv2.erode(edges, kernel, iterations=1)
        
        return edges

    def denoise(self, image: np.ndarray) -> np.ndarray:
        """
        图像去噪
        
        Args:
            image: 输入图像
            
        Returns:
            去噪后的图像
        """
        params = self.denoise_config["params"]
        
        if self.denoise_config["method"] == "bilateral":
            denoised = cv2.bilateralFilter(
                image,
                params["d"],
                params["sigma_color"],
                params["sigma_space"]
            )
        else:
            denoised = cv2.fastNlMeansDenoisingColored(image)
            
        return denoised

    def standardize_size(
        self, 
        image: np.ndarray,
        target_size: Tuple[int, int] = (512, 512)
    ) -> np.ndarray:
        """
        标准化图像尺寸
        
        Args:
            image: 输入图像
            target_size: 目标尺寸
            
        Returns:
            调整后的图像
        """
        return cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)

    def process(
        self,
        image: np.ndarray,
        target_size: Optional[Tuple[int, int]] = None
    ) -> Dict[str, np.ndarray]:
        """
        执行完整的预处理流程
        
        Args:
            image: 输入图像
            target_size: 可选的目标尺寸
            
        Returns:
            包含处理结果的字典:
            - cleaned: 去除白底后的图像
            - edges: 边缘图
            - denoised: 去噪后的图像
            - final: 最终处理结果
        """
        # 1. 去除白底
        cleaned = self.remove_white_background(image)
        
        # 2. 去噪
        denoised = self.denoise(cleaned)
        
        # 3. 边缘检测
        edges = self.detect_edges(denoised)
        
        # 4. 尺寸标准化
        if target_size:
            final = self.standardize_size(edges, target_size)
        else:
            final = edges
            
        return {
            "cleaned": cleaned,
            "edges": edges,
            "denoised": denoised,
            "final": final
        } 