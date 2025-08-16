#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TWGI (Thinking While Generating Images) Interface

A comprehensive Python wrapper for TWGI models, providing unified API access
to subgoal generation and critique models for architectural design tasks.

Key Features:
- Automatic model loading and initialization
- Support for both visual and text-only generation modes
- Integrated error handling and logging
- Performance metrics tracking
"""

import os
import sys
import time
import json
import torch
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Tuple
from PIL import Image
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add model paths
TWGI_BASE_PATH = Path(__file__).parent.parent / "ArchiFuture/tools/visual_thinking"
MODEL_PATH = TWGI_BASE_PATH / "models"
CODE_PATH = TWGI_BASE_PATH / "code"

# Add custom transformers to path
sys.path.insert(0, str(CODE_PATH / "transformers/src"))

# Import TWGI components
try:
    from transformers import AnoleForCausalLM, AnoleImageProcessor, AnoleConfig
    logger.info("Successfully imported TWGI transformers")
except ImportError as e:
    logger.error(f"Failed to import TWGI transformers: {e}")
    logger.error("Please ensure TWGI models are properly installed")
    raise

class TWGIGenerator:
    """
    Main interface for TWGI model operations
    
    Provides high-level API for:
    - Subgoal generation from architectural images
    - Design critique and evaluation
    - Multi-modal reasoning with visual and textual inputs
    """
    
    def __init__(self, device: Optional[str] = None):
        """
        Initialize TWGI generator
        
        Args:
            device: Computing device ('cuda', 'cpu', or None for auto-detect)
        """
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Initializing TWGI on device: {self.device}")
        
        # Model components
        self.subgoal_model = None
        self.subgoal_processor = None
        self.critique_model = None
        self.critique_processor = None
        
        # Model paths
        self.subgoal_model_path = MODEL_PATH / "twgi-subgoal-anole-7b"
        self.critique_model_path = MODEL_PATH / "twgi-critique-anole-7b"
        
        # Performance tracking
        self.last_generation_time = 0
        self.total_tokens_generated = 0
        
    def load_models(self, load_subgoal: bool = True, load_critique: bool = False) -> Dict[str, bool]:
        """
        Load TWGI models with automatic path detection
        
        Args:
            load_subgoal: Whether to load subgoal generation model
            load_critique: Whether to load critique model
            
        Returns:
            Dictionary with loading status for each model
        """
        status = {
            'subgoal_loaded': False,
            'critique_loaded': False,
            'errors': []
        }
        
        # Load subgoal model
        if load_subgoal:
            logger.info("Loading subgoal generation model...")
            try:
                if not self.subgoal_model_path.exists():
                    raise FileNotFoundError(f"Subgoal model not found at {self.subgoal_model_path}")
                
                # Load processor
                self.subgoal_processor = AnoleImageProcessor.from_pretrained(
                    str(self.subgoal_model_path),
                    trust_remote_code=True
                )
                
                # Load model
                self.subgoal_model = AnoleForCausalLM.from_pretrained(
                    str(self.subgoal_model_path),
                    trust_remote_code=True,
                    torch_dtype=torch.bfloat16,
                    device_map=self.device
                )
                
                self.subgoal_model.eval()
                status['subgoal_loaded'] = True
                logger.info("Subgoal model loaded successfully")
                
            except Exception as e:
                error_msg = f"Failed to load subgoal model: {str(e)}"
                logger.error(error_msg)
                status['errors'].append(error_msg)
        
        # Load critique model
        if load_critique:
            logger.info("Loading critique model...")
            try:
                if not self.critique_model_path.exists():
                    raise FileNotFoundError(f"Critique model not found at {self.critique_model_path}")
                
                # Load processor
                self.critique_processor = AnoleImageProcessor.from_pretrained(
                    str(self.critique_model_path),
                    trust_remote_code=True
                )
                
                # Load model
                self.critique_model = AnoleForCausalLM.from_pretrained(
                    str(self.critique_model_path),
                    trust_remote_code=True,
                    torch_dtype=torch.bfloat16,
                    device_map=self.device
                )
                
                self.critique_model.eval()
                status['critique_loaded'] = True
                logger.info("Critique model loaded successfully")
                
            except Exception as e:
                error_msg = f"Failed to load critique model: {str(e)}"
                logger.error(error_msg)
                status['errors'].append(error_msg)
        
        return status
    
    def check_models_available(self) -> Dict[str, bool]:
        """
        Check which TWGI models are available in the model directory
        
        Returns:
            Dictionary indicating availability of each model
        """
        return {
            'subgoal_available': self.subgoal_model_path.exists(),
            'critique_available': self.critique_model_path.exists(),
            'subgoal_path': str(self.subgoal_model_path),
            'critique_path': str(self.critique_model_path)
        }
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about loaded models
        
        Returns:
            Dictionary with model information
        """
        info = {
            'device': self.device,
            'models_loaded': {
                'subgoal': self.subgoal_model is not None,
                'critique': self.critique_model is not None
            },
            'model_paths': {
                'subgoal': str(self.subgoal_model_path),
                'critique': str(self.critique_model_path)
            }
        }
        
        # Add memory usage if models are loaded
        if self.subgoal_model is not None:
            info['subgoal_params'] = sum(p.numel() for p in self.subgoal_model.parameters())
        if self.critique_model is not None:
            info['critique_params'] = sum(p.numel() for p in self.critique_model.parameters())
            
        return info 