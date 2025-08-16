#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
TWGI Method Comparison Experiment - Recovery Version
Features real-time saving and checkpoint recovery functionality
"""

import os
import sys
import json
import time
import asyncio
import statistics
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
import base64
import openai

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import TWGI interface
from twgi_interface import TWGIGenerator
from final_optimization_config import BALANCED_OPTIMAL

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Experiment configuration
EXPERIMENTAL_CONFIG = {
    "sites": ["commercial_real.jpg", "industrial_real.jpg", "residential_real.jpg", "villa_real.jpg"],
    "methods": ["optimized_twgi", "text_only_twgi", "gpt4o_baseline"],
    "repetitions": 3,
    "total_tests": 36
}

# Unified comprehensive prompt (same prompt for all methods to ensure fairness)
COMPREHENSIVE_PROMPT = """Analyze this architectural site and develop a comprehensive building design with expert-level spatial reasoning:

COMPREHENSIVE SPATIAL ANALYSIS:
SITE ANALYSIS & POSITIONING:
• Cardinal orientation mapping: solar exposure analysis, shadow studies, microclimate assessment
• Visual connectivity matrix: key views, vista lines, visual barriers, scenic opportunities
• Adjacency relationships: neighboring buildings, urban context, infrastructure interfaces
• Accessibility networks: vehicular access, pedestrian circulation, public transport integration
• Topographic analysis: site levels, drainage patterns, natural features, grading strategies

SPATIAL PROGRAMMING & ORGANIZATION:
• Functional zoning strategy: public/private gradients, activity mapping, program relationships
• Circulation hierarchy design: primary/secondary paths, vertical circulation optimization
• Spatial sequence planning: entry experience, transition zones, destination spaces, wayfinding
• Scale relationship studies: building-to-site, room-to-room, human scale considerations
• Flexibility planning: adaptive spaces, future expansion scenarios, multi-use capabilities

DESIGN DEVELOPMENT & MASSING:
• Architectural parti development: core design concept, spatial organization principles
• Massing strategy: volumetric composition, scale modulation, contextual response
• Facade system design: window placement, material selection, environmental performance
• Interior spatial organization: room layouts, corridor systems, gathering spaces
• Landscape integration: outdoor spaces, green infrastructure, site boundary conditions

TECHNICAL & PERFORMANCE INTEGRATION:
• Structural system design: load-bearing strategy, spanning systems, foundation approach
• Environmental systems: natural ventilation, daylighting optimization, thermal performance
• Sustainability integration: energy efficiency, water management, renewable systems
• Building code compliance: accessibility requirements, safety regulations, zoning conformance

Generate detailed professional architectural analysis with specific dimensional considerations, orientation decisions, and relationship mappings throughout your design process."""

class RecoveryExperiment:
    """Experiment recovery manager"""
    
    def __init__(self):
        self.results_file = "results/method_comparison_recovery.json"
        self.twgi_generator = None
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # Create results directory
        os.makedirs('results', exist_ok=True)
        
        # Load existing results
        self.completed_tests = self.load_existing_results()
        
    def load_existing_results(self) -> Dict:
        """Load existing experiment results"""
        if os.path.exists(self.results_file):
            try:
                with open(self.results_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    logger.info(f"Found existing results: {len(data.get('individual_results', []))} tests")
                    return data
            except Exception as e:
                logger.warning(f"Failed to load existing results: {e}")
        
        return {
            "experiment_config": EXPERIMENTAL_CONFIG,
            "timestamp": datetime.now().isoformat(),
            "individual_results": [],
            "summary_statistics": {}
        }
    
    def save_results(self):
        """Save current results to file"""
        try:
            with open(self.results_file, 'w', encoding='utf-8') as f:
                json.dump(self.completed_tests, f, ensure_ascii=False, indent=2)
            logger.info(f"Results saved: {len(self.completed_tests['individual_results'])} tests")
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
    
    def is_test_completed(self, site: str, method: str, repetition: int) -> bool:
        """Check if a specific test has been completed"""
        for result in self.completed_tests['individual_results']:
            if (result['site'] == site and 
                result['method'] == method and 
                result['repetition'] == repetition):
                return True
        return False
    
    def initialize_twgi(self):
        """Initialize TWGI generator"""
        if not self.twgi_generator:
            logger.info("Initializing TWGI generator...")
            self.twgi_generator = TWGIGenerator()
            
            # Load models
            logger.info("Loading TWGI models...")
            status = self.twgi_generator.load_models(load_subgoal=True, load_critique=False)
            
            if not status['subgoal_loaded']:
                logger.error("Failed to load TWGI models")
                return False
            
            logger.info("TWGI models loaded successfully")
        
        return True
    
    def evaluate_quality(self, text: str, site_type: str) -> float:
        """Evaluate design quality"""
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
        
        text_lower = text.lower()
        
        # Count occurrences
        spatial_count = sum(1 for term in spatial_terms if term in text_lower)
        professional_count = sum(1 for term in professional_terms if term in text_lower)
        
        # Calculate quality score
        quality_score = (
            spatial_count * 3 +
            professional_count * 2.5 +
            min(30, len(text.split()) / 10)
        )
        
        return min(100, quality_score)
    
    async def run_single_test(self, site_path: str, site_type: str, method: str, repetition: int) -> Optional[Dict]:
        """Run a single test"""
        try:
            start_time = time.time()
            
            if method == "optimized_twgi":
                result = await self.test_optimized_twgi(site_path, site_type)
            elif method == "text_only_twgi":
                result = await self.test_text_only_twgi(site_path, site_type)
            elif method == "gpt4o_baseline":
                result = await self.test_gpt4o_baseline(site_path, site_type)
            else:
                return None
            
            generation_time = time.time() - start_time
            
            if result and result.get('success', False):
                return {
                    "site": os.path.basename(site_path),
                    "site_type": site_type,
                    "method": method,
                    "repetition": repetition,
                    "success": True,
                    "generated_text": result['text'],
                    "quality_score": result['quality_score'],
                    "generation_time": generation_time,
                    "timestamp": datetime.now().isoformat(),
                    "evaluation_details": result.get('evaluation_details', {})
                }
            
        except Exception as e:
            logger.error(f"Test failed {method} - {site_type} - Rep{repetition}: {e}")
        
        return None
    
    async def test_optimized_twgi(self, site_path: str, site_type: str) -> Dict:
        """Test optimized TWGI (visual + text)"""
        if not self.initialize_twgi():
            return {"success": False}
        
        try:
            result = self.twgi_generator.generate_subgoals(
                image_path=site_path,
                prompt=COMPREHENSIVE_PROMPT,
                max_length=1536,
                temperature=0.7,
                text_only=False  # Use visual input
            )
            
            if result['status'] == 'success':
                text = result['output']['subgoals_text']
                quality_score = self.evaluate_quality(text, site_type)
                
                return {
                    "success": True,
                    "text": text,
                    "quality_score": quality_score,
                    "evaluation_details": {
                        "tokens": result['output']['total_tokens'],
                        "method": "optimized_twgi_visual"
                    }
                }
        except Exception as e:
            logger.error(f"Optimized TWGI test failed: {e}")
        
        return {"success": False}
    
    async def test_text_only_twgi(self, site_path: str, site_type: str) -> Dict:
        """Test text-only TWGI"""
        if not self.initialize_twgi():
            return {"success": False}
        
        try:
            # Create text description
            site_descriptions = {
                "commercial": "Urban commercial site with street frontage and mixed-use context",
                "industrial": "Industrial zone with infrastructure access and logistics requirements",
                "residential": "Residential area with community context and family-oriented environment",
                "villa": "Premium residential site with natural landscape and privacy considerations"
            }
            
            text_prompt = f"{site_descriptions.get(site_type, 'Architectural site')}. {COMPREHENSIVE_PROMPT}"
            
            result = self.twgi_generator.generate_subgoals(
                image_path=site_path,
                prompt=text_prompt,
                max_length=1536,
                temperature=0.7,
                text_only=True  # Text only mode
            )
            
            if result['status'] == 'success':
                text = result['output']['subgoals_text']
                quality_score = self.evaluate_quality(text, site_type)
                
                return {
                    "success": True,
                    "text": text,
                    "quality_score": quality_score,
                    "evaluation_details": {"method": "text_only_twgi"}
                }
        except Exception as e:
            logger.error(f"Text-only TWGI test failed: {e}")
        
        return {"success": False}
    
    async def test_gpt4o_baseline(self, site_path: str, site_type: str) -> Dict:
        """Test GPT-4o baseline (using same comprehensive prompt)"""
        if not self.openai_api_key:
            logger.error("OpenAI API key not found")
            return {"success": False}
        
        try:
            client = openai.OpenAI(api_key=self.openai_api_key)
            
            # Encode image
            with open(site_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": COMPREHENSIVE_PROMPT
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1536,
                temperature=0.7
            )
            
            text = response.choices[0].message.content
            quality_score = self.evaluate_quality(text, site_type)
            
            return {
                "success": True,
                "text": text,
                "quality_score": quality_score,
                "evaluation_details": {"method": "gpt4o_evaluation"}
            }
            
        except Exception as e:
            logger.error(f"GPT-4o test failed: {e}")
            return {"success": False}
    
    async def run_experiment(self):
        """Run the complete experiment with recovery support"""
        logger.info("="*60)
        logger.info("TWGI METHOD COMPARISON EXPERIMENT (WITH RECOVERY)")
        logger.info("="*60)
        
        sites = [
            ("data/real_sites/commercial_real.jpg", "commercial"),
            ("data/real_sites/industrial_real.jpg", "industrial"),
            ("data/real_sites/residential_real.jpg", "residential"),
            ("data/real_sites/villa_real.jpg", "villa")
        ]
        
        total_tests = len(sites) * len(EXPERIMENTAL_CONFIG['methods']) * EXPERIMENTAL_CONFIG['repetitions']
        completed_count = len(self.completed_tests['individual_results'])
        
        logger.info(f"Total tests: {total_tests}")
        logger.info(f"Already completed: {completed_count}")
        logger.info(f"Remaining: {total_tests - completed_count}")
        
        test_count = 0
        
        for site_path, site_type in sites:
            for method in EXPERIMENTAL_CONFIG['methods']:
                for rep in range(1, EXPERIMENTAL_CONFIG['repetitions'] + 1):
                    test_count += 1
                    
                    # Check if already completed
                    if self.is_test_completed(os.path.basename(site_path), method, rep):
                        logger.info(f"[{test_count}/{total_tests}] Skipping completed: {site_type} - {method} - Rep{rep}")
                        continue
                    
                    logger.info(f"[{test_count}/{total_tests}] Testing: {site_type} - {method} - Rep{rep}")
                    
                    # Run test
                    result = await self.run_single_test(site_path, site_type, method, rep)
                    
                    if result:
                        self.completed_tests['individual_results'].append(result)
                        self.save_results()
                        logger.info(f"  Success! Quality score: {result['quality_score']:.1f}")
                    else:
                        logger.error(f"  Failed!")
                    
                    # Rate limiting
                    await asyncio.sleep(2)
        
        # Generate summary
        self.generate_summary()
        logger.info("\nExperiment completed!")
        logger.info(f"Results saved to: {self.results_file}")
    
    def generate_summary(self):
        """Generate summary statistics"""
        results = self.completed_tests['individual_results']
        
        # Group by method
        method_stats = {}
        for method in EXPERIMENTAL_CONFIG['methods']:
            method_results = [r for r in results if r['method'] == method]
            if method_results:
                scores = [r['quality_score'] for r in method_results]
                times = [r['generation_time'] for r in method_results]
                
                method_stats[method] = {
                    'count': len(method_results),
                    'quality_score': {
                        'mean': statistics.mean(scores),
                        'std': statistics.stdev(scores) if len(scores) > 1 else 0,
                        'min': min(scores),
                        'max': max(scores)
                    },
                    'generation_time': {
                        'mean': statistics.mean(times),
                        'std': statistics.stdev(times) if len(times) > 1 else 0
                    }
                }
        
        self.completed_tests['summary_statistics'] = method_stats
        self.save_results()
        
        # Print summary
        print("\n" + "="*60)
        print("EXPERIMENT SUMMARY")
        print("="*60)
        
        for method, stats in method_stats.items():
            print(f"\n{method.upper()}:")
            print(f"  Tests completed: {stats['count']}")
            print(f"  Quality score: {stats['quality_score']['mean']:.1f} ± {stats['quality_score']['std']:.1f}")
            print(f"  Generation time: {stats['generation_time']['mean']:.1f}s ± {stats['generation_time']['std']:.1f}s")

async def main():
    """Main function"""
    experiment = RecoveryExperiment()
    await experiment.run_experiment()

if __name__ == "__main__":
    asyncio.run(main()) 