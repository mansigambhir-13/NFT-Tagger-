# Setup Guide

Complete setup instructions for the puzzle-based NFT AI pipeline.

## Prerequisites

- Python 3.10+ or 3.11
- OpenAI API key (for difficulty testing) OR Anthropic API key
- Optional: GPU for local art generation

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required environment variables:
- `OPENAI_API_KEY` - For GPT-based difficulty testing
- OR `ANTHROPIC_API_KEY` - For Claude-based testing

### 3. Configure Puzzle Generation

Edit `config/puzzle_config.yaml` to customize:
- Enabled categories
- Difficulty levels
- Complexity factors

### 4. Configure Traits

Edit `config/traits_config.yaml` to customize:
- Factions
- Tiers
- Perks
- Lore templates

## Quick Start

### Generate Test Puzzles

```bash
# Generate 10 logic puzzles
python scripts/puzzle_generator.py --category logic --difficulty 3 --count 10

# Generate batch of 100 puzzles
python scripts/puzzle_batch_generator.py --count 100
```

### Test Difficulty

```bash
# Test puzzles with AI
python scripts/puzzle_tester.py --puzzle-file data/puzzles/batch_001.json
```

### Generate Metadata

```bash
# Generate metadata from puzzles
python scripts/metadata_generator.py \
  --puzzles data/puzzles/batch_001.json \
  --difficulty-scores data/puzzles/batch_001_test_results.json
```

## Optional: Art Generation

### Local Art Generation (GPU Required)

```bash
# Install additional dependencies
pip install diffusers accelerate transformers

# Generate art
python scripts/art_pipeline.py \
  --metadata-file data/metadata/batch_metadata.json \
  --use-local
```

### Using Jupyter Notebook

See `notebooks/art_pipeline.ipynb` for interactive art generation.

## Project Structure

```
AI NFT/
├── scripts/
│   ├── puzzle_generator.py       # Generate individual puzzles
│   ├── puzzle_batch_generator.py  # Mass puzzle generation
│   ├── puzzle_tester.py           # AI difficulty testing
│   ├── metadata_generator.py      # NFT metadata generation
│   └── art_pipeline.py            # Optional art generation
├── config/
│   ├── puzzle_config.yaml         # Puzzle settings
│   └── traits_config.yaml         # NFT trait definitions
├── data/
│   ├── puzzles/                   # Generated puzzles
│   ├── metadata/                  # NFT metadata
│   └── art/                       # Generated art (optional)
└── notebooks/
    └── art_pipeline.ipynb          # Art generation notebook
```

## Troubleshooting

### OpenAI API Errors

```bash
# Check API key
echo $OPENAI_API_KEY

# Test connection
python -c "from openai import OpenAI; print('OK')"
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Puzzle Generation Issues

- Check `config/puzzle_config.yaml` syntax
- Verify categories are enabled
- Check difficulty levels are valid (1-5)

### Metadata Generation Issues

- Ensure puzzles have required fields (category, difficulty, solution)
- Check trait config matches puzzle categories
- Verify difficulty scores file format

## Next Steps

- [Generate your first batch](./README.md#quick-start)
- [Test puzzle difficulty](./docs/PUZZLES.md#testing-difficulty)
- [Create metadata](./README.md#quick-start)
