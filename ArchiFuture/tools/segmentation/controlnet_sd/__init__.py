"""
ControlNet + Stable Diffusion 线稿提取模块

该模块提供了针对建筑线稿的专业处理能力，结合了ControlNet和Stable Diffusion
用于提升线稿质量和细节表现。

Version: 0.1.0
"""

from .controlnet_extractor import ControlNetExtractor
from .preprocessor import PreProcessor
from .utils.quality_metrics import QualityEvaluator

__version__ = "0.1.0"
__author__ = "ArchiFuture Team" 