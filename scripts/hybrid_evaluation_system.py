#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Hybrid Evaluation System for Architectural Design Quality

This system combines three evaluation methods:
1. Objective rule-based evaluation (40%)
2. DeepSeek language model evaluation (30%)
3. GPT-4o multi-modal evaluation (30%)

The hybrid approach addresses the ceiling effect in single-model evaluations
and provides more balanced and discriminative scoring.
"""

import os
import re
import json
import time
import logging
import statistics
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import openai
from openai import OpenAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HybridEvaluationSystem:
    """
    Hybrid evaluation system for architectural design quality assessment
    
    Combines multiple evaluation methods with fixed weights:
    - 40% Objective evaluation (rule-based)
    - 30% DeepSeek evaluation (language model)
    - 30% GPT-4o evaluation (multi-modal model)
    """
    
    def __init__(self):
        """Initialize the hybrid evaluation system"""
        self.weights = {
            'objective': 0.4,
            'deepseek': 0.3,
            'gpt4o': 0.3
        }
        
        # API clients
        self.deepseek_client = None
        self.gpt4o_client = None
        
        # Initialize API clients
        self._initialize_api_clients()
        
        # Evaluation criteria
        self.spatial_terms = [
            'orientation', 'circulation', 'zoning', 'massing', 'facade',
            'setback', 'footprint', 'adjacency', 'axis', 'hierarchy',
            'threshold', 'transition', 'permeability', 'porosity', 'scale',
            'proportion', 'rhythm', 'datum', 'grid', 'module'
        ]
        
        self.professional_terms = [
            'program', 'typology', 'fenestration', 'cantilever', 'atrium',
            'curtain wall', 'structural bay', 'load-bearing', 'span',
            'column grid', 'floor plate', 'core', 'envelope', 'thermal mass'
        ]
        
        self.design_stages = [
            'site analysis', 'concept', 'schematic', 'development', 'technical'
        ]
        
    def _initialize_api_clients(self):
        """Initialize API clients for DeepSeek and GPT-4o"""
        # DeepSeek client
        deepseek_key = os.getenv('DEEPSEEK_API_KEY')
        if deepseek_key:
            self.deepseek_client = OpenAI(
                api_key=deepseek_key,
                base_url="https://api.deepseek.com/v1"
            )
            logger.info("DeepSeek API client initialized")
        else:
            logger.warning("DeepSeek API key not found")
            
        # GPT-4o client
        openai_key = os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.gpt4o_client = OpenAI(api_key=openai_key)
            logger.info("GPT-4o API client initialized")
        else:
            logger.warning("OpenAI API key not found")
    
    def evaluate_design_quality(self, design_text: str, site_type: str) -> Dict[str, float]:
        """
        Evaluate design quality using hybrid approach
        
        Args:
            design_text: Generated architectural design text
            site_type: Type of site (commercial, residential, etc.)
            
        Returns:
            Dictionary containing detailed scores
        """
        logger.info(f"Starting evaluation for {site_type} type text...")
        
        # 1. Objective evaluation (40%)
        objective_score = self._objective_evaluation(design_text, site_type)
        logger.info(f"Objective score: {objective_score}")
        
        # 2. DeepSeek evaluation (30%)
        deepseek_score = self._deepseek_evaluation(design_text, site_type)
        
        # 3. GPT-4o evaluation (30%)
        gpt4o_score = self._gpt4o_evaluation(design_text, site_type)
        
        # Calculate hybrid score
        hybrid_score = (
            self.weights['objective'] * objective_score +
            self.weights['deepseek'] * deepseek_score +
            self.weights['gpt4o'] * gpt4o_score
        )
        
        return {
            'overall_quality_score': hybrid_score,
            'objective_score': objective_score,
            'deepseek_score': deepseek_score,
            'gpt4o_score': gpt4o_score,
            'detailed_scores': {
                'spatial_reasoning': self._evaluate_spatial_reasoning(design_text),
                'professional_terminology': self._evaluate_professional_terminology(design_text),
                'design_stages': self._evaluate_design_stages(design_text),
                'dimensional_consideration': self._evaluate_dimensions(design_text),
                'structured_approach': self._evaluate_structure(design_text)
            }
        }
    
    def _objective_evaluation(self, design_text: str, site_type: str) -> float:
        """
        Rule-based objective evaluation
        
        Evaluates:
        - Spatial reasoning (0-30 points)
        - Professional terminology (0-25 points)
        - Design stages coverage (0-20 points)
        - Dimensional considerations (0-15 points)
        - Structured approach (0-10 points)
        """
        scores = {
            'spatial_reasoning': self._evaluate_spatial_reasoning(design_text),
            'professional_terminology': self._evaluate_professional_terminology(design_text),
            'design_stages': self._evaluate_design_stages(design_text),
            'dimensional_consideration': self._evaluate_dimensions(design_text),
            'structured_approach': self._evaluate_structure(design_text)
        }
        
        # Site-specific adjustments
        site_multipliers = {
            'commercial': 1.0,
            'residential': 0.95,
            'industrial': 0.9,
            'villa': 1.05
        }
        
        total_score = sum(scores.values())
        multiplier = site_multipliers.get(site_type, 1.0)
        
        return min(100, total_score * multiplier)
    
    def _evaluate_spatial_reasoning(self, text: str) -> float:
        """Evaluate spatial reasoning quality (0-30 points)"""
        text_lower = text.lower()
        
        # Count spatial terms
        spatial_count = sum(1 for term in self.spatial_terms if term in text_lower)
        
        # Check for spatial relationships
        spatial_patterns = [
            r'north|south|east|west',
            r'adjacent to|next to|beside',
            r'between.*and',
            r'surrounding|enclosed|open',
            r'public.*private|private.*public'
        ]
        
        pattern_count = sum(1 for pattern in spatial_patterns 
                          if re.search(pattern, text_lower))
        
        # Calculate score (max 30)
        score = min(30, (spatial_count * 2) + (pattern_count * 3))
        
        return score
    
    def _evaluate_professional_terminology(self, text: str) -> float:
        """Evaluate use of professional terminology (0-25 points)"""
        text_lower = text.lower()
        
        # Count professional terms
        term_count = sum(1 for term in self.professional_terms if term in text_lower)
        
        # Check for technical descriptions
        technical_patterns = [
            r'\d+\s*(m|meter|metre|ft|foot|feet)',
            r'\d+\s*(floor|story|storey)',
            r'\d+%|percent',
            r'ratio|coefficient'
        ]
        
        technical_count = sum(1 for pattern in technical_patterns 
                            if re.search(pattern, text_lower))
        
        # Calculate score (max 25)
        score = min(25, (term_count * 2.5) + (technical_count * 2))
        
        return score
    
    def _evaluate_design_stages(self, text: str) -> float:
        """Evaluate coverage of design stages (0-20 points)"""
        text_lower = text.lower()
        
        stages_mentioned = sum(1 for stage in self.design_stages if stage in text_lower)
        
        # Additional patterns for design process
        process_patterns = [
            r'analysis|analyze|assess',
            r'concept|idea|vision',
            r'develop|refine|iterate',
            r'detail|specify|document'
        ]
        
        process_count = sum(1 for pattern in process_patterns 
                          if re.search(pattern, text_lower))
        
        # Calculate score (max 20)
        score = min(20, (stages_mentioned * 4) + (process_count * 2))
        
        return score
    
    def _evaluate_dimensions(self, text: str) -> float:
        """Evaluate dimensional considerations (0-15 points)"""
        # Find all dimensional references
        dimension_pattern = r'\d+\.?\d*\s*(m|meter|metre|ft|foot|feet|km|mile)'
        dimensions = re.findall(dimension_pattern, text.lower())
        
        # Find area/volume references
        area_pattern = r'\d+\.?\d*\s*(sqm|sq\.m|square meter|sf|sq\.ft)'
        areas = re.findall(area_pattern, text.lower())
        
        # Calculate score (max 15)
        score = min(15, len(dimensions) * 2 + len(areas) * 3)
        
        return score
    
    def _evaluate_structure(self, text: str) -> float:
        """Evaluate structured approach (0-10 points)"""
        # Check for structured elements
        has_sections = bool(re.search(r'(first|second|third|finally|step \d+|phase \d+)', text.lower()))
        has_bullet_points = bool(re.search(r'[•\-\*]\s+\w', text))
        has_numbering = bool(re.search(r'\d+\.\s+\w', text))
        has_clear_paragraphs = len(text.split('\n\n')) > 3
        
        # Calculate score (max 10)
        score = 0
        if has_sections: score += 3
        if has_bullet_points: score += 2
        if has_numbering: score += 2
        if has_clear_paragraphs: score += 3
        
        return min(10, score)
    
    def _deepseek_evaluation(self, design_text: str, site_type: str) -> float:
        """Evaluate using DeepSeek language model"""
        if not self.deepseek_client:
            logger.warning("DeepSeek client not available, using default score")
            return 75.0
        
        try:
            prompt = f"""Evaluate this architectural design for a {site_type} site.
Score from 0-100 based on:
1. Design coherence and logic
2. Technical feasibility
3. Site appropriateness
4. Innovation and creativity
5. Completeness of solution

Design text:
{design_text[:1500]}...

Provide only a numeric score (0-100):"""
            
            response = self.deepseek_client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=10
            )
            
            score_text = response.choices[0].message.content.strip()
            score = float(re.findall(r'\d+\.?\d*', score_text)[0])
            
            logger.info(f"DeepSeek score: {score}")
            return min(100, max(0, score))
            
        except Exception as e:
            logger.error(f"DeepSeek evaluation error: {e}")
            return 75.0
    
    def _gpt4o_evaluation(self, design_text: str, site_type: str) -> float:
        """Evaluate using GPT-4o model"""
        if not self.gpt4o_client:
            logger.warning("GPT-4o client not available, using default score")
            return 70.0
        
        try:
            prompt = f"""As an architecture professor, evaluate this {site_type} design.
Consider:
1. Spatial organization quality
2. Response to site context
3. Functional program resolution
4. Technical integration
5. Design innovation

Design:
{design_text[:1500]}...

Score (0-100):"""
            
            response = self.gpt4o_client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=10
            )
            
            score_text = response.choices[0].message.content.strip()
            score = float(re.findall(r'\d+\.?\d*', score_text)[0])
            
            logger.info(f"GPT-4o score: {score}")
            return min(100, max(0, score))
            
        except Exception as e:
            logger.error(f"GPT-4o evaluation error: {e}")
            return 70.0
    
    def evaluate_batch(self, designs: List[Dict[str, str]]) -> List[Dict[str, float]]:
        """
        Evaluate multiple designs in batch
        
        Args:
            designs: List of dicts with 'text' and 'site_type' keys
            
        Returns:
            List of evaluation results
        """
        results = []
        
        for i, design in enumerate(designs):
            logger.info(f"Evaluating design {i+1}/{len(designs)}")
            
            result = self.evaluate_design_quality(
                design['text'],
                design['site_type']
            )
            
            results.append(result)
            
            # Rate limiting
            if i < len(designs) - 1:
                time.sleep(1)
        
        return results
    
    def get_evaluation_summary(self, results: List[Dict[str, float]]) -> Dict[str, any]:
        """
        Generate summary statistics from evaluation results
        
        Args:
            results: List of evaluation results
            
        Returns:
            Summary statistics
        """
        if not results:
            return {}
        
        # Extract scores
        overall_scores = [r['overall_quality_score'] for r in results]
        objective_scores = [r['objective_score'] for r in results]
        deepseek_scores = [r['deepseek_score'] for r in results]
        gpt4o_scores = [r['gpt4o_score'] for r in results]
        
        summary = {
            'count': len(results),
            'overall': {
                'mean': statistics.mean(overall_scores),
                'std': statistics.stdev(overall_scores) if len(overall_scores) > 1 else 0,
                'min': min(overall_scores),
                'max': max(overall_scores)
            },
            'objective': {
                'mean': statistics.mean(objective_scores),
                'std': statistics.stdev(objective_scores) if len(objective_scores) > 1 else 0
            },
            'deepseek': {
                'mean': statistics.mean(deepseek_scores),
                'std': statistics.stdev(deepseek_scores) if len(deepseek_scores) > 1 else 0
            },
            'gpt4o': {
                'mean': statistics.mean(gpt4o_scores),
                'std': statistics.stdev(gpt4o_scores) if len(gpt4o_scores) > 1 else 0
            }
        }
        
        return summary


def main():
    """Example usage of the hybrid evaluation system"""
    # Initialize system
    evaluator = HybridEvaluationSystem()
    
    # Example design text
    sample_design = """
    Site Analysis: The commercial site is located at a prominent corner with 
    dual street frontage. The 5000 sqm plot has excellent visibility and 
    accessibility from the main arterial road.
    
    Design Concept: Proposing a 12-story mixed-use development with ground 
    floor retail (1500 sqm), office spaces on floors 2-8 (7000 sqm), and 
    residential units on the upper floors. The building massing creates a 
    strong urban edge while providing a public plaza at the corner.
    
    Technical Integration: Steel frame construction with composite floor slabs 
    allows for flexible column-free spaces. Curtain wall system with high-
    performance glazing ensures energy efficiency. Core placement optimizes 
    floor plate efficiency at 85%.
    """
    
    # Evaluate
    result = evaluator.evaluate_design_quality(sample_design, "commercial")
    
    # Print results
    print("Evaluation Results:")
    print(f"Overall Score: {result['overall_quality_score']:.1f}/100")
    print(f"- Objective: {result['objective_score']:.1f}")
    print(f"- DeepSeek: {result['deepseek_score']:.1f}")
    print(f"- GPT-4o: {result['gpt4o_score']:.1f}")
    
    print("\nDetailed Scores:")
    for criterion, score in result['detailed_scores'].items():
        print(f"- {criterion}: {score:.1f}")


if __name__ == "__main__":
    main() 