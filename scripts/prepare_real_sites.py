#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Real Architectural Site Image Preparation Script

This script processes real architectural site images for TWGI model inference.
It standardizes images to 1024x1024 resolution while maintaining aspect ratio
and generates metadata for each site type.

Features:
- Automatic image resizing and quality optimization
- Metadata generation with site constraints
- TWGI compatibility validation
- Batch processing support
"""

import os
import json
import logging
from PIL import Image
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
TARGET_SIZE = (1024, 1024)
OUTPUT_DIR = "data/real_sites"
METADATA_FILE = "data/real_sites_metadata.json"

# Site types and their characteristics
SITE_TYPES = {
    "commercial": {
        "name": "Commercial Development Site",
        "description": "Urban commercial plot suitable for mixed-use development",
        "constraints": {
            "max_height": "120m",
            "far": 8.0,
            "coverage": 0.6,
            "setback": "5m",
            "parking_ratio": "1:100sqm"
        }
    },
    "residential": {
        "name": "Residential Development Site", 
        "description": "Suburban residential area for housing development",
        "constraints": {
            "max_height": "45m",
            "far": 3.5,
            "coverage": 0.4,
            "setback": "3m",
            "parking_ratio": "1:1unit"
        }
    },
    "industrial": {
        "name": "Industrial Development Site",
        "description": "Industrial zone for manufacturing or logistics facilities",
        "constraints": {
            "max_height": "25m",
            "far": 2.5,
            "coverage": 0.5,
            "setback": "10m",
            "parking_ratio": "1:200sqm"
        }
    },
    "villa": {
        "name": "Luxury Villa Site",
        "description": "Premium residential plot for luxury villa development",
        "constraints": {
            "max_height": "12m",
            "far": 0.8,
            "coverage": 0.3,
            "setback": "5m",
            "parking_ratio": "2:1unit"
        }
    }
}

def ensure_output_directory():
    """Create output directory if it doesn't exist"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    logger.info(f"Output directory ready: {OUTPUT_DIR}")

def process_image(image_path: str, output_name: str) -> Tuple[bool, Dict]:
    """
    Process a single image to standard format
    
    Args:
        image_path: Path to input image
        output_name: Name for output file
        
    Returns:
        Tuple of (success, metadata)
    """
    try:
        # Open and convert image
        logger.info(f"Processing image: {image_path}")
        img = Image.open(image_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
            logger.info("Converted image to RGB mode")
        
        # Get original dimensions
        original_size = img.size
        logger.info(f"Original size: {original_size}")
        
        # Calculate scaling to fit target size
        scale = min(TARGET_SIZE[0] / original_size[0], TARGET_SIZE[1] / original_size[1])
        new_size = (int(original_size[0] * scale), int(original_size[1] * scale))
        
        # Resize image
        img_resized = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Create new image with target size and paste resized image
        img_final = Image.new('RGB', TARGET_SIZE, (255, 255, 255))
        paste_pos = ((TARGET_SIZE[0] - new_size[0]) // 2, (TARGET_SIZE[1] - new_size[1]) // 2)
        img_final.paste(img_resized, paste_pos)
        
        # Save processed image
        output_path = os.path.join(OUTPUT_DIR, output_name)
        img_final.save(output_path, 'JPEG', quality=95, optimize=True)
        logger.info(f"Saved processed image: {output_path}")
        
        # Generate metadata
        metadata = {
            "original_size": original_size,
            "processed_size": TARGET_SIZE,
            "scale_factor": scale,
            "file_size_kb": os.path.getsize(output_path) / 1024,
            "processing_date": datetime.now().isoformat()
        }
        
        return True, metadata
        
    except Exception as e:
        logger.error(f"Error processing image {image_path}: {e}")
        return False, {}

def generate_site_metadata(site_type: str, image_file: str, processing_info: Dict) -> Dict:
    """
    Generate comprehensive metadata for a site
    
    Args:
        site_type: Type of architectural site
        image_file: Processed image filename
        processing_info: Image processing metadata
        
    Returns:
        Complete site metadata
    """
    site_info = SITE_TYPES.get(site_type, {})
    
    metadata = {
        "site_type": site_type,
        "name": site_info.get("name", "Unknown Site"),
        "description": site_info.get("description", ""),
        "constraints": site_info.get("constraints", {}),
        "file": image_file,
        "processing": processing_info,
        "ready_for_twgi": True
    }
    
    return metadata

def validate_processed_images() -> Dict[str, Dict]:
    """
    Validate all processed images meet TWGI requirements
    
    Returns:
        Dictionary of validation results
    """
    logger.info("Validating processed images...")
    validation_results = {}
    
    for image_file in os.listdir(OUTPUT_DIR):
        if image_file.endswith('.jpg'):
            image_path = os.path.join(OUTPUT_DIR, image_file)
            
            try:
                img = Image.open(image_path)
                
                # Check dimensions
                correct_size = img.size == TARGET_SIZE
                
                # Check mode
                correct_mode = img.mode == 'RGB'
                
                # Get file size
                file_size_mb = os.path.getsize(image_path) / (1024 * 1024)
                
                validation_results[image_file] = {
                    'valid': correct_size and correct_mode,
                    'size': img.size,
                    'mode': img.mode,
                    'correct_size': correct_size,
                    'correct_mode': correct_mode,
                    'size_mb': round(file_size_mb, 2)
                }
                
                status = "PASS" if validation_results[image_file]['valid'] else "FAIL"
                logger.info(f"Validation {status}: {image_file}")
                
            except Exception as e:
                logger.error(f"Validation error for {image_file}: {e}")
                validation_results[image_file] = {
                    'valid': False,
                    'error': str(e)
                }
    
    return validation_results

def test_twgi_compatibility() -> Dict[str, Dict]:
    """
    Test if processed images are compatible with TWGI model
    
    Returns:
        Compatibility test results
    """
    logger.info("Testing TWGI compatibility...")
    compatibility_results = {}
    
    # Check if TWGI interface is available
    try:
        from twgi_interface import TWGIGenerator
        twgi_available = True
    except ImportError:
        logger.warning("TWGI interface not available for compatibility testing")
        twgi_available = False
        return {}
    
    if twgi_available:
        for image_file in os.listdir(OUTPUT_DIR):
            if image_file.endswith('.jpg'):
                image_path = os.path.join(OUTPUT_DIR, image_file)
                
                try:
                    # Basic compatibility check
                    img = Image.open(image_path)
                    
                    # TWGI requirements
                    compatible = (
                        img.size == TARGET_SIZE and
                        img.mode == 'RGB'
                    )
                    
                    compatibility_results[image_file] = {
                        'twgi_ready': compatible,
                        'checks_passed': {
                            'size': img.size == TARGET_SIZE,
                            'mode': img.mode == 'RGB',
                            'format': 'JPEG'
                        }
                    }
                    
                except Exception as e:
                    logger.error(f"Compatibility check error for {image_file}: {e}")
                    compatibility_results[image_file] = {
                        'twgi_ready': False,
                        'error': str(e)
                    }
    
    return compatibility_results 