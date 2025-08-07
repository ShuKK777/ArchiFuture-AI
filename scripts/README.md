# TWGI Architectural Design AI System

## Project Overview

TWGI (Thinking While Generating Images) is a multi-modal AI system specifically developed for architectural design tasks. By integrating visual thinking and text generation capabilities, it enables intelligent analysis of architectural sites and generation of design proposals.

### Core Features

- **Multi-modal Understanding**: Processes both architectural site images and text descriptions
- **Chain-of-Thought Reasoning**: Employs CoT methods for spatial reasoning
- **Professional Design Generation**: Generates design proposals with professional terminology
- **Hybrid Evaluation System**: 40% objective scoring + 30% DeepSeek + 30% GPT-4o

### Performance Metrics

The optimized system achieves:
- **Quality Score**: 87.5/100 (173% improvement)
- **Spatial Term Density**: 16 terms/text (1130% improvement)
- **Professional Terms**: 13 architectural vocabulary items
- **Generation Time**: 53-106 seconds

## Quick Start

### Environment Requirements

- Python 3.8+
- CUDA 11.7+ (recommended)
- At least 16GB GPU memory
- 50GB disk space (for models)

### Installation Steps

```bash
# 1. Clone repository
git clone <repository_url>
cd scripts

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API keys
export OPENAI_API_KEY="your-api-key"
export DEEPSEEK_API_KEY="your-deepseek-key"
```

## Team Collaboration Workflow

### 1. Development Environment Setup

Each team member should:

```bash
# Fork project to personal repository
# Clone to local
git clone https://github.com/YOUR_USERNAME/twgi-architectural-ai.git
cd twgi-architectural-ai/scripts

# Add upstream repository
git remote add upstream https://github.com/ORIGINAL_OWNER/twgi-architectural-ai.git

# Create personal development branch
git checkout -b feature/your-feature-name
```

### 2. Daily Development Flow

```bash
# Sync latest code before starting work
git fetch upstream
git checkout main
git merge upstream/main

# Create new feature branch
git checkout -b feature/new-feature

# Run tests after development
python method_comparison_recovery.py --test  # Test main functionality

# Commit code
git add .
git commit -m "feat: add new feature description"
git push origin feature/new-feature
```

### 3. Code Review Process

1. **Pre-PR Checklist**:
   - [ ] Code follows PEP 8 standards
   - [ ] Added necessary comments and documentation
   - [ ] Passes all test cases
   - [ ] Updated relevant documentation

2. **PR Template**:
```markdown
## Change Description
Brief description of this PR's purpose and changes

## Change Type
- [ ] Bug fix
- [ ] New feature
- [ ] Performance optimization
- [ ] Documentation update

## Test Results
- Test environment:
- Test results:
- Performance impact:

## Related Issues
Fixes #(issue number)
```

### 4. Experiment Collaboration Flow

When conducting new experiments:

```bash
# 1. Create experiment branch
git checkout -b experiment/parameter-tuning-v2

# 2. Run experiment and save results
python advanced_optimization.py --save-checkpoint
# Experiments auto-save to results/experiment_YYYYMMDD_HHMMSS.json

# 3. Analyze results
python final_analysis_from_results.py --input results/experiment_*.json

# 4. Record experiment log
echo "## Experiment Date: $(date)
Parameter config: ...
Experiment results: ...
Conclusions: ..." >> experiments.log

# 5. Commit experiment results
git add results/ experiments.log
git commit -m "exp: parameter tuning - max_length impact analysis"
```

### 5. Data Management Standards

```bash
# Data directory structure
data/
├── real_sites/          # Original site images
│   └── *.jpg           # 1024x1024 standardized images
├── experiments/         # Experiment data
│   └── exp_YYYYMMDD/   # Organized by date
└── results/            # Result files
    ├── *.json          # Experiment results
    └── *.csv           # Statistical data
```

### 6. Task Assignment Suggestions

**Core Development Task Allocation**:

1. **Model Optimization Team**:
   - Responsible files: `twgi_interface.py`, `final_optimization_config.py`
   - Tasks: Optimize inference speed, reduce memory usage

2. **Evaluation System Team**:
   - Responsible files: `hybrid_evaluation_system.py`, `reevaluate_with_fixed_weights.py`
   - Tasks: Improve evaluation metrics, add new evaluation dimensions

3. **Experiment Analysis Team**:
   - Responsible files: `method_comparison_recovery.py`, `final_analysis_from_results.py`
   - Tasks: Design new experiments, generate analysis reports

4. **Data Processing Team**:
   - Responsible files: `prepare_real_sites.py`
   - Tasks: Expand supported site types, improve image preprocessing

### 7. Version Release Process

```bash
# 1. Update version number (setup.py)
version="1.1.0"

# 2. Run complete test suite
python -m pytest tests/

# 3. Generate changelog
git log --oneline --decorate > CHANGELOG.md

# 4. Create release tag
git tag -a v$version -m "Release version $version"
git push origin v$version

# 5. Build release package
python setup.py sdist bdist_wheel
```

## Project Structure

```
scripts/
├── Core Modules
│   ├── twgi_interface.py              # TWGI model interface
│   ├── hybrid_evaluation_system.py    # Hybrid evaluation system
│   └── final_optimization_config.py   # Optimization configuration
│
├── Experiment Scripts
│   ├── method_comparison_recovery.py  # Main experiment script (with checkpoint recovery)
│   ├── advanced_optimization.py       # Parameter optimization
│   └── reevaluate_with_fixed_weights.py  # Fixed weight evaluation
│
├── Data Processing
│   └── prepare_real_sites.py          # Site image preprocessing
│
├── Analysis Tools
│   └── final_analysis_from_results.py # Result analysis and visualization
│
└── Configuration Files
    ├── README.md                      # This document
    ├── requirements.txt               # Dependency list
    ├── setup.py                       # Installation configuration
    ├── LICENSE                        # MIT license
    └── .gitignore                     # Git ignore rules
```

## Usage

### 1. Basic Usage

```python
from twgi_interface import TWGIGenerator

# Initialize generator
generator = TWGIGenerator()

# Load models
generator.load_models(load_subgoal=True, load_critique=True)

# Generate design proposal
result = generator.generate_subgoals(
    image_path="path/to/site_image.jpg",
    prompt="Analyze this commercial site and propose a building design",
    max_length=2560,
    temperature=0.5
)

print(result['output']['subgoals_text'])
```

### 2. Run Complete Experiments

```bash
# Method comparison experiment (TWGI vs GPT-4o) - supports checkpoint recovery
python method_comparison_recovery.py

# Parameter optimization experiment
python advanced_optimization.py

# Fixed weight re-evaluation
python reevaluate_with_fixed_weights.py

# Generate analysis reports and charts
python final_analysis_from_results.py
```

### 3. Site Image Preprocessing

```bash
# Prepare real site images (resize to 1024x1024)
python prepare_real_sites.py
```

## Experiment Results

### Method Performance Comparison

| Method | Hybrid Score | Spatial Terms | Generation Time |
|--------|-------------|---------------|-----------------|
| Optimized TWGI | 87.5±1.0 | 16 | 78s |
| GPT-4o Baseline | 83.9±2.2 | 10 | 45s |
| Text-only TWGI | 67.4±12.0 | 8 | 65s |

### Optimal Parameter Configuration

- **Optimized Premium**: max_length=2560, temperature=0.5
- **Balanced Optimal**: max_length=1536, temperature=0.7

## Configuration Details

### TWGI Configuration Parameters

```python
config = {
    "prompt_type": "comprehensive",  # Prompt type
    "max_length": 1536,             # Maximum generation length
    "temperature": 0.7,             # Temperature parameter
    "enable_visual": True,          # Enable visual input
    "expected_quality": 80.0,       # Expected quality score
    "expected_spatial_terms": 12    # Expected spatial terms
}
```

### Evaluation Weights

- Objective Score: 40% (rule-based evaluation)
- DeepSeek Score: 30% (language model evaluation)
- GPT-4o Score: 30% (multi-modal evaluation)

## Output Files

After running experiments, the following files are generated:

```
results/
├── method_comparison_experiment.json  # Raw experiment data
├── fixed_weights_evaluation.json     # Re-evaluation results
└── optimization_results.json         # Optimization experiment results

figures/
├── method_comparison.png             # Method comparison chart
├── site_adaptation_heatmap.png      # Site adaptability heatmap
├── performance_hierarchy.png         # Performance hierarchy chart
└── quality_distribution.png         # Quality distribution chart

reports/
├── section_5_3_academic.md          # Academic paper section
├── method_statistics.csv            # Statistical data table
└── site_performance.csv             # Site performance table
```

## Contributors

- **Wang Yike**: System architecture design, algorithm development, experimental validation
- Other contributors listed on project homepage

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Contact

For questions or suggestions, please contact via:
- Issue: Submit issues on GitHub
- Email: [Project email]

---

**Note**: Running this project requires downloading TWGI pre-trained models (~42GB). Please ensure sufficient storage space and network bandwidth. 