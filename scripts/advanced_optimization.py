#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Advanced Optimization Experiment for TWGI Parameters

This script systematically tests different parameter combinations to find
the optimal configuration for architectural design generation.

Parameters tested:
- max_length: [1024, 1536, 2048, 2560, 3072]
- temperature: [0.4, 0.5, 0.6, 0.7]
- prompt_type: [simple, detailed, comprehensive, spatial, methodology]
"""

import os
import sys
import json
import time
import torch
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from itertools import product
import statistics

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from twgi_interface import TWGIGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Optimization parameters to test
OPTIMIZATION_PARAMS = {
    'max_length': [1024, 1536, 2048, 2560, 3072],
    'temperature': [0.4, 0.5, 0.6, 0.7],
    'prompt_type': ['simple', 'detailed', 'comprehensive', 'detailed_spatial', 'design_methodology']
}

# Prompt templates for different types
PROMPT_TEMPLATES = {
    'simple': "Analyze this architectural site and propose a building design.",
    
    'detailed': """Analyze this architectural site image and provide:
1. Site analysis and constraints
2. Design concept and strategy
3. Building program and layout
4. Technical considerations""",
    
    'comprehensive': """Analyze this architectural site and develop a comprehensive building design.

SITE ANALYSIS:
Evaluate orientation, context, topography, access, and environmental factors.

DESIGN DEVELOPMENT:
1. Conceptual approach and architectural parti
2. Functional programming and spatial organization
3. Structural system and material selection
4. Environmental performance and sustainability
5. Regulatory compliance and code requirements

Provide specific dimensions, ratios, and technical specifications throughout.""",
    
    'detailed_spatial': """Focus on spatial design for this architectural site.

SPATIAL ANALYSIS REQUIREMENTS:
- Site relationships and adjacencies
- Circulation patterns and movement flows
- Public vs private space hierarchies
- Indoor-outdoor spatial connections
- Volumetric composition and massing

Emphasize three-dimensional thinking and spatial sequences.""",
    
    'design_methodology': """Apply systematic design methodology to this site.

PROCESS STAGES:
1. Site inventory and analysis
2. Program development and requirements
3. Conceptual design alternatives
4. Design development and refinement
5. Technical resolution and detailing

Document design decisions with rationale at each stage."""
}

# Expected quality benchmarks
QUALITY_BENCHMARKS = {
    'spatial_terms_min': 8,
    'professional_terms_min': 10,
    'quality_score_min': 70,
    'text_length_min': 300
}

class OptimizationExperiment:
    def __init__(self, test_image: str = "data/real_sites/commercial_real.jpg"):
        """Initialize optimization experiment"""
        self.test_image = test_image
        self.generator = TWGIGenerator()
        self.results = []
        self.best_config = None
        self.best_score = 0
        
    def evaluate_quality(self, text: str) -> Dict[str, float]:
        """
        Evaluate the quality of generated text
        
        Returns:
            Dictionary with quality metrics
        """
        # Spatial reasoning terms
        spatial_terms = [
            'orientation', 'circulation', 'zoning', 'massing', 'facade',
            'setback', 'footprint', 'adjacency', 'axis', 'hierarchy',
            'threshold', 'transition', 'permeability', 'porosity', 'scale'
        ]
        
        # Professional terminology
        professional_terms = [
            'program', 'typology', 'fenestration', 'cantilever', 'atrium',
            'curtain wall', 'structural bay', 'load-bearing', 'span',
            'column grid', 'floor plate', 'core', 'envelope', 'thermal'
        ]
        
        # Design process stages
        design_stages = [
            'analysis', 'concept', 'development', 'technical', 'detail'
        ]
        
        text_lower = text.lower()
        
        # Count occurrences
        spatial_count = sum(1 for term in spatial_terms if term in text_lower)
        professional_count = sum(1 for term in professional_terms if term in text_lower)
        stage_count = sum(1 for stage in design_stages if stage in text_lower)
        
        # Check for dimensional specifications
        import re
        dimension_pattern = r'\d+\.?\d*\s*(m|meter|ft|feet|floor|story)'
        dimensions = re.findall(dimension_pattern, text_lower)
        
        # Calculate quality score
        quality_score = (
            spatial_count * 3 +
            professional_count * 2.5 +
            stage_count * 5 +
            len(dimensions) * 2 +
            min(30, len(text.split()) / 10)  # Length bonus
        )
        
        # Normalize to 0-100
        quality_score = min(100, quality_score)
        
        return {
            'quality_score': quality_score,
            'spatial_terms': spatial_count,
            'professional_terms': professional_count,
            'design_stages': stage_count,
            'dimensions_mentioned': len(dimensions),
            'word_count': len(text.split()),
            'avg_sentence_length': len(text.split()) / max(1, text.count('.'))
        }
    
    def test_configuration(self, config: Dict) -> Dict:
        """
        Test a single configuration
        
        Args:
            config: Dictionary with max_length, temperature, prompt_type
            
        Returns:
            Test results dictionary
        """
        logger.info(f"Testing config: {config}")
        
        try:
            # Get prompt template
            prompt = PROMPT_TEMPLATES[config['prompt_type']]
            
            # Generate design
            start_time = time.time()
            result = self.generator.generate_subgoals(
                image_path=self.test_image,
                prompt=prompt,
                max_length=config['max_length'],
                temperature=config['temperature']
            )
            generation_time = time.time() - start_time
            
            if result['status'] != 'success':
                logger.error(f"Generation failed: {result.get('error', 'Unknown error')}")
                return None
            
            # Extract generated text
            generated_text = result['output']['subgoals_text']
            
            # Evaluate quality
            quality_metrics = self.evaluate_quality(generated_text)
            
            # Compile results
            test_result = {
                'config': config,
                'generation_time': round(generation_time, 2),
                'tokens_generated': result['output']['total_tokens'],
                'quality_metrics': quality_metrics,
                'efficiency_score': quality_metrics['quality_score'] / generation_time,
                'text_preview': generated_text[:500] + '...' if len(generated_text) > 500 else generated_text,
                'timestamp': datetime.now().isoformat()
            }
            
            # Log results
            logger.info(f"Quality score: {quality_metrics['quality_score']:.1f}")
            logger.info(f"Spatial terms: {quality_metrics['spatial_terms']}")
            logger.info(f"Generation time: {generation_time:.1f}s")
            
            return test_result
            
        except Exception as e:
            logger.error(f"Error testing configuration: {e}")
            return None
    
    def run_optimization(self, sample_size: int = 1):
        """
        Run the optimization experiment
        
        Args:
            sample_size: Number of runs per configuration
        """
        logger.info("Starting TWGI parameter optimization...")
        
        # Load model once
        logger.info("Loading TWGI model...")
        load_status = self.generator.load_models(load_subgoal=True, load_critique=False)
        
        if not load_status['subgoal_loaded']:
            logger.error("Failed to load TWGI model")
            return
        
        logger.info("Model loaded successfully")
        
        # Generate all configurations
        all_configs = []
        for max_len, temp, prompt_type in product(
            OPTIMIZATION_PARAMS['max_length'],
            OPTIMIZATION_PARAMS['temperature'],
            OPTIMIZATION_PARAMS['prompt_type']
        ):
            all_configs.append({
                'max_length': max_len,
                'temperature': temp,
                'prompt_type': prompt_type
            })
        
        logger.info(f"Testing {len(all_configs)} configurations...")
        
        # Test each configuration
        for i, config in enumerate(all_configs):
            logger.info(f"\nConfiguration {i+1}/{len(all_configs)}")
            
            config_results = []
            for run in range(sample_size):
                if sample_size > 1:
                    logger.info(f"Run {run+1}/{sample_size}")
                
                result = self.test_configuration(config)
                if result:
                    config_results.append(result)
                
                # Rate limiting
                time.sleep(2)
            
            # Average results for this configuration
            if config_results:
                avg_quality = statistics.mean([r['quality_metrics']['quality_score'] for r in config_results])
                avg_time = statistics.mean([r['generation_time'] for r in config_results])
                avg_efficiency = statistics.mean([r['efficiency_score'] for r in config_results])
                
                summary = {
                    'config': config,
                    'runs': len(config_results),
                    'avg_quality_score': avg_quality,
                    'avg_generation_time': avg_time,
                    'avg_efficiency_score': avg_efficiency,
                    'individual_results': config_results
                }
                
                self.results.append(summary)
                
                # Track best configuration
                if avg_quality > self.best_score:
                    self.best_score = avg_quality
                    self.best_config = config
                    logger.info(f"New best config found! Score: {avg_quality:.1f}")
        
        # Save results
        self.save_results()
        self.generate_report()
    
    def save_results(self):
        """Save optimization results to file"""
        output_file = f"results/optimization_experiment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        os.makedirs('results', exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'experiment_info': {
                    'timestamp': datetime.now().isoformat(),
                    'test_image': self.test_image,
                    'parameters_tested': OPTIMIZATION_PARAMS,
                    'total_configurations': len(self.results)
                },
                'best_configuration': {
                    'config': self.best_config,
                    'score': self.best_score
                },
                'all_results': self.results
            }, f, indent=2)
        
        logger.info(f"Results saved to {output_file}")
    
    def generate_report(self):
        """Generate optimization report"""
        print("\n" + "="*60)
        print("TWGI PARAMETER OPTIMIZATION REPORT")
        print("="*60)
        
        print(f"\nBest Configuration Found:")
        print(f"  Max Length: {self.best_config['max_length']}")
        print(f"  Temperature: {self.best_config['temperature']}")
        print(f"  Prompt Type: {self.best_config['prompt_type']}")
        print(f"  Quality Score: {self.best_score:.1f}")
        
        # Sort results by quality score
        sorted_results = sorted(self.results, key=lambda x: x['avg_quality_score'], reverse=True)
        
        print("\nTop 5 Configurations:")
        print("-"*60)
        print(f"{'Rank':<5} {'Max Len':<8} {'Temp':<6} {'Prompt Type':<20} {'Quality':<8} {'Time(s)':<8}")
        print("-"*60)
        
        for i, result in enumerate(sorted_results[:5]):
            config = result['config']
            print(f"{i+1:<5} {config['max_length']:<8} {config['temperature']:<6} "
                  f"{config['prompt_type']:<20} {result['avg_quality_score']:<8.1f} "
                  f"{result['avg_generation_time']:<8.1f}")
        
        # Analysis by parameter
        print("\nParameter Impact Analysis:")
        print("-"*40)
        
        # Analyze max_length impact
        print("\nMax Length Impact:")
        for length in OPTIMIZATION_PARAMS['max_length']:
            length_results = [r for r in self.results if r['config']['max_length'] == length]
            if length_results:
                avg_score = statistics.mean([r['avg_quality_score'] for r in length_results])
                print(f"  {length}: {avg_score:.1f} avg quality")
        
        # Analyze temperature impact
        print("\nTemperature Impact:")
        for temp in OPTIMIZATION_PARAMS['temperature']:
            temp_results = [r for r in self.results if r['config']['temperature'] == temp]
            if temp_results:
                avg_score = statistics.mean([r['avg_quality_score'] for r in temp_results])
                print(f"  {temp}: {avg_score:.1f} avg quality")
        
        # Analyze prompt type impact
        print("\nPrompt Type Impact:")
        for prompt_type in OPTIMIZATION_PARAMS['prompt_type']:
            prompt_results = [r for r in self.results if r['config']['prompt_type'] == prompt_type]
            if prompt_results:
                avg_score = statistics.mean([r['avg_quality_score'] for r in prompt_results])
                print(f"  {prompt_type}: {avg_score:.1f} avg quality")
        
        print("\n" + "="*60)

def main():
    """Run the optimization experiment"""
    # Initialize experiment
    experiment = OptimizationExperiment()
    
    # Run optimization
    experiment.run_optimization(sample_size=1)  # Increase for more robust results
    
    print("\nOptimization experiment completed!")

if __name__ == "__main__":
    main() 