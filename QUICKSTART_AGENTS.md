# 🚀 Quick Start: Using Agents

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

## Basic Usage

### 1. Generate Puzzles (Agent)

```bash
# Natural language
python run_agent.py orchestrate --request "Generate 100 logic puzzles"

# Direct command
python run_agent.py generate-puzzles --count 100 --categories "logic,math,cipher"
```

### 2. Test Puzzles (Agent)

```bash
python run_agent.py test-puzzles --puzzle-file data/puzzles/batch_001.json
```

### 3. Generate Metadata (Agent)

```bash
python run_agent.py generate-metadata \
  --puzzle-file data/puzzles/batch_001.json \
  --scores-file data/puzzles/scores.json
```

### 4. Complete Pipeline (Agent)

```bash
python run_agent.py pipeline \
  --count 1000 \
  --categories "logic,math,cipher,pattern,riddle" \
  --generate-art
```

## Python API

```python
from agents import NFTOrchestratorAgent

# Initialize
orchestrator = NFTOrchestratorAgent()

# Run complete pipeline
result = orchestrator.run_pipeline(
    puzzle_count=100,
    categories=["logic", "math"],
    generate_art=False
)

print(f"Generated {result['summary']['puzzles_generated']} puzzles")
print(f"Created {result['summary']['metadata_generated']} metadata files")
```

## Natural Language Interface

```python
from agents import NFTOrchestratorAgent

orchestrator = NFTOrchestratorAgent()

# Ask in natural language
result = orchestrator.execute(
    "Generate 50 puzzles, test them with AI, and create metadata"
)
```

## What Gets Generated

1. **Puzzles** → `data/puzzles/batch_*.json`
2. **Difficulty Scores** → `data/puzzles/*_scores.json`
3. **Metadata** → `data/metadata/*.json`
4. **Art** → `data/art/*.png` (if enabled)

All ready for backend/blockchain integration!

