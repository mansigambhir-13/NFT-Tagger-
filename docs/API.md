# API Reference

Documentation for all scripts and modules.

## Scripts

### puzzle_generator.py

Generate individual puzzles by category and difficulty.

**Usage:**
```bash
python scripts/puzzle_generator.py [OPTIONS]
```

**Options:**
- `--category, -c`: Puzzle category (logic, math, cipher, pattern, riddle)
- `--difficulty, -d`: Difficulty level 1-5 (default: 3)
- `--count, -n`: Number of puzzles (default: 1)
- `--output, -o`: Output JSON file
- `--seed, -s`: Random seed

**Example:**
```bash
python scripts/puzzle_generator.py --category cipher --difficulty 4 --count 5
```

### puzzle_batch_generator.py

Mass generate puzzles for production.

**Usage:**
```bash
python scripts/puzzle_batch_generator.py [OPTIONS]
```

**Options:**
- `--count, -n`: Total puzzles to generate (default: 1000)
- `--output-dir, -o`: Output directory (default: ./data/puzzles)
- `--categories`: Comma-separated categories
- `--difficulty-dist`: Distribution string (e.g., "1:10,2:20,3:40,4:20,5:10")
- `--seed, -s`: Random seed
- `--batch-size`: Puzzles per file (default: 100)

**Example:**
```bash
python scripts/puzzle_batch_generator.py \
  --count 1000 \
  --difficulty-dist "1:10,2:20,3:40,4:20,5:10" \
  --categories "logic,math,cipher"
```

### puzzle_tester.py

Test puzzles with AI to measure difficulty.

**Usage:**
```bash
python scripts/puzzle_tester.py [OPTIONS]
```

**Options:**
- `--puzzle-file`: JSON file with puzzles (required)
- `--output, -o`: Output JSON file
- `--model`: Model to use (default: gpt-4)
- `--provider`: AI provider (openai, anthropic)
- `--timeout`: Timeout per puzzle (seconds)

**Example:**
```bash
python scripts/puzzle_tester.py \
  --puzzle-file data/puzzles/batch_001.json \
  --model gpt-4 \
  --output data/puzzles/batch_001_scores.json
```

### metadata_generator.py

Generate ERC-721 compliant NFT metadata.

**Usage:**
```bash
python scripts/metadata_generator.py [OPTIONS]
```

**Options:**
- `--puzzles`: Puzzles JSON file (required)
- `--difficulty-scores`: Difficulty scores JSON file
- `--output-dir, -o`: Output directory
- `--start-id`: Starting token ID (default: 1)
- `--collection`: Collection name
- `--base-uri`: Base URI

**Example:**
```bash
python scripts/metadata_generator.py \
  --puzzles data/puzzles/batch_001.json \
  --difficulty-scores data/puzzles/batch_001_scores.json \
  --output-dir data/metadata
```

### art_pipeline.py

Generate art for NFTs (optional).

**Usage:**
```bash
python scripts/art_pipeline.py [OPTIONS]
```

**Options:**
- `--metadata-file`: Metadata JSON file (required)
- `--output-dir, -o`: Output directory
- `--use-local`: Use local model (requires GPU)
- `--model`: Model to use

**Example:**
```bash
python scripts/art_pipeline.py \
  --metadata-file data/metadata/batch_metadata.json \
  --use-local
```

## Python API

### PuzzleGenerator

```python
from scripts.puzzle_generator import PuzzleGenerator

generator = PuzzleGenerator()

# Generate puzzle
puzzle = generator.generate_puzzle(
    category="logic",
    difficulty_level=3
)

print(puzzle.puzzle_text)
print(puzzle.solution)
```

### PuzzleTester

```python
from scripts.puzzle_tester import PuzzleTester

tester = PuzzleTester(model="gpt-4", provider="openai")

# Test single puzzle
result = tester.test_puzzle(puzzle_dict)
print(f"Difficulty score: {result['difficulty_score']}/10")
print(f"Solved in: {result['solve_time_seconds']}s")
```

### NFTMetadataGenerator

```python
from scripts.metadata_generator import NFTMetadataGenerator

generator = NFTMetadataGenerator(
    collection_name="CyberKeycards",
    base_uri="https://yourproject.com/nft"
)

# Generate metadata
metadata = generator.generate_metadata(
    token_id=1,
    puzzle=puzzle_dict,
    difficulty_score=7.5
)

print(metadata["name"])
print(metadata["attributes"])
```

## Output Formats

### Puzzle Format

```json
{
  "id": "puzzle_00001",
  "category": "logic",
  "difficulty": 3,
  "puzzle_text": "Puzzle description...",
  "solution": "Answer",
  "hint": "Hint text"
}
```

### Difficulty Test Result

```json
{
  "puzzle_id": "puzzle_00001",
  "category": "logic",
  "difficulty": 3,
  "ai_answer": "AI's answer",
  "correct_answer": "Correct answer",
  "is_correct": true,
  "solve_time_seconds": 12.5,
  "difficulty_score": 7.2,
  "status": "success"
}
```

### Metadata Format

```json
{
  "name": "CyberKeycards #0001",
  "description": "Lore description...",
  "image": "https://yourproject.com/nft/images/0001.png",
  "attributes": [
    {"trait_type": "Faction", "value": "Logic Lords"},
    {"trait_type": "Tier", "value": "Gold"},
    {"trait_type": "Difficulty", "value": 3}
  ]
}
```
