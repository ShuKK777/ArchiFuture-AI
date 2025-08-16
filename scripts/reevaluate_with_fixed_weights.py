#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Re-evaluate all experiment results using fixed-weight hybrid scoring system
Weights: 40% objective score + 30% DeepSeek + 30% GPT-4o
"""

import json
import os
import time
from datetime import datetime
from hybrid_evaluation_system import HybridEvaluationSystem

def reevaluate_all_results():
    """Re-evaluate all experiment results"""
    print("="*80)
    print("Re-evaluating experiment results using fixed-weight hybrid scoring system")
    print("Weights: 40% objective score + 30% DeepSeek + 30% GPT-4o")
    print("="*80)
    
    # Load original experiment results
    with open('results/method_comparison_recovery.json', 'r', encoding='utf-8') as f:
        original_data = json.load(f)
    
    # Initialize evaluation system
    evaluator = HybridEvaluationSystem()
    
    # Prepare storage for re-evaluated results
    reevaluated_results = []
    
    # Process each experiment result
    for i, result in enumerate(original_data['individual_results']):
        print(f"\n[{i+1}/36] Evaluating {result['site']} - {result['method']} - Repetition {result['repetition']}")
        
        # Re-evaluate
        eval_result = evaluator.evaluate_design_quality(
            result['generated_text'],
            result['site_type']
        )
        
        # Build new result record
        new_result = {
            'site': result['site'],
            'site_type': result['site_type'],
            'method': result['method'],
            'repetition': result['repetition'],
            'original_score': result['quality_score'],
            'new_hybrid_score': eval_result['overall_quality_score'],
            'score_difference': eval_result['overall_quality_score'] - result['quality_score'],
            'improvement_ratio': eval_result['overall_quality_score'] / result['quality_score'] if result['quality_score'] > 0 else 0,
            'detailed_evaluation': {
                'objective_score': eval_result['objective_score'],
                'deepseek_score': eval_result['deepseek_score'],
                'gpt4o_score': eval_result['gpt4o_score']
            }
        }
        
        print(f"  Original score: {result['quality_score']}")
        print(f"  New hybrid score: {eval_result['overall_quality_score']}")
        print(f"  Difference: {new_result['score_difference']:+.1f}")
        
        reevaluated_results.append(new_result)
        
        # Rate limiting for API calls
        time.sleep(1)
    
    # Save re-evaluated results
    output_data = {
        'evaluation_method': 'Fixed-weight hybrid scoring',
        'weights': {
            'objective': 0.4,
            'deepseek': 0.3,
            'gpt4o': 0.3
        },
        'timestamp': datetime.now().isoformat(),
        'original_experiment': original_data['experiment_config'],
        'reevaluated_results': reevaluated_results
    }
    
    output_file = 'results/fixed_weights_evaluation.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print("="*80)
    print("Evaluation complete! Generating statistical summary...")
    
    # Calculate summary statistics
    from collections import defaultdict
    method_scores = defaultdict(list)
    
    for result in reevaluated_results:
        method_scores[result['method']].append(result['new_hybrid_score'])
    
    print("\nAverage scores by method:")
    for method, scores in method_scores.items():
        avg_score = sum(scores) / len(scores)
        min_score = min(scores)
        max_score = max(scores)
        print(f"{method}:")
        print(f"  Average score: {avg_score:.1f}")
        print(f"  Score range: {min_score:.1f} - {max_score:.1f}")
    
    print(f"\nResults saved to: {output_file}")

if __name__ == "__main__":
    reevaluate_all_results() 