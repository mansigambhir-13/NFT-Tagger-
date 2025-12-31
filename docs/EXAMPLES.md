# Usage Examples

Complete examples for all pipeline components.

## Table of Contents

1. [Basic Puzzle Generation](#basic-puzzle-generation)
2. [Batch Processing](#batch-processing)
3. [Difficulty Testing](#difficulty-testing)
4. [Metadata Generation](#metadata-generation)
5. [Art Generation](#art-generation)
6. [Agent Usage](#agent-usage)
7. [Complete Pipeline](#complete-pipeline)

---

## Basic Puzzle Generation

### Generate Single Puzzle

```python
from scripts.puzzle_generator import PuzzleGenerator

generator = PuzzleGenerator()

# Generate a logic puzzle with difficulty 3
puzzle = generator.generate_puzzle("logic", 3)

print(f"Category: {puzzle.category}")
print(f"Difficulty: {puzzle.difficulty}")
print(f"Puzzle: {puzzle.puzzle_text}")
print(f"Solution: {puzzle.solution}")
print(f"Hint: {puzzle.hint}")
```

### Generate Multiple Puzzles

```python
from scripts.puzzle_generator import PuzzleGenerator

generator = PuzzleGenerator()

puzzles = []
for category in ["logic", "math", "cipher"]:
    for difficulty in [1, 2, 3]:
        puzzle = generator.generate_puzzle(category, difficulty)
        puzzles.append(puzzle.to_dict())

# Save to file
import json
with open("puzzles.json", "w") as f:
    json.dump(puzzles, f, indent=2)
```

---

## Batch Processing

### Generate Large Batch

```python
from scripts.puzzle_batch_generator import PuzzleGenerator
import json

generator = PuzzleGenerator()

# Generate 1000 puzzles
puzzles = []
for i in range(1000):
    category = ["logic", "math", "cipher", "pattern", "riddle"][i % 5]
    difficulty = [1, 2, 3, 4, 5][i % 5]
    puzzle = generator.generate_puzzle(category, difficulty)
    puzzle_dict = puzzle.to_dict()
    puzzle_dict["id"] = f"puzzle_{i+1:05d}"
    puzzles.append(puzzle_dict)

# Save in batches
batch_size = 100
for i in range(0, len(puzzles), batch_size):
    batch = puzzles[i:i+batch_size]
    with open(f"data/puzzles/batch_{i//batch_size+1:03d}.json", "w") as f:
        json.dump(batch, f, indent=2)
```

### Custom Difficulty Distribution

```python
from scripts.puzzle_batch_generator import PuzzleGenerator
import random

generator = PuzzleGenerator()

# Custom distribution: 10% easy, 20% medium, 40% hard, 20% expert, 10% master
difficulty_weights = {1: 0.1, 2: 0.2, 3: 0.4, 4: 0.2, 5: 0.1}

puzzles = []
for i in range(100):
    category = random.choice(["logic", "math", "cipher"])
    
    # Select difficulty based on weights
    rand = random.random()
    cumulative = 0
    difficulty = 1
    for diff, weight in sorted(difficulty_weights.items()):
        cumulative += weight
        if rand <= cumulative:
            difficulty = diff
            break
    
    puzzle = generator.generate_puzzle(category, difficulty)
    puzzles.append(puzzle.to_dict())
```

---

## Difficulty Testing

### Test Single Puzzle

```python
from scripts.puzzle_tester import PuzzleTester

tester = PuzzleTester(model="gpt-4", provider="openai")

puzzle = {
    "id": "test_001",
    "category": "logic",
    "difficulty": 3,
    "puzzle_text": "If all roses are flowers, and this is a rose, what is it?",
    "solution": "flower",
    "hint": "Think about categories"
}

result = tester.test_puzzle(puzzle)

print(f"Difficulty Score: {result['difficulty_score']}/10")
print(f"Solve Time: {result['solve_time_seconds']}s")
print(f"Correct: {result['is_correct']}")
```

### Test Batch with Statistics

```python
from scripts.puzzle_tester import PuzzleTester
import json

# Load puzzles
with open("data/puzzles/batch_001.json", "r") as f:
    puzzles = json.load(f)

# Test with GPT-3.5 (faster/cheaper)
tester = PuzzleTester(model="gpt-3.5-turbo", provider="openai")

results = tester.test_batch(puzzles)

# Print statistics
stats = results["statistics"]
print(f"Total tested: {stats['total']}")
print(f"Average difficulty: {stats['average_difficulty_score']}/10")
print(f"Average solve time: {stats['average_solve_time']}s")
print(f"AI accuracy: {stats['accuracy']}%")

# Save results
with open("data/puzzles/batch_001_scores.json", "w") as f:
    json.dump(results, f, indent=2)
```

---

## Metadata Generation

### Generate Single Metadata

```python
from scripts.metadata_generator import NFTMetadataGenerator

generator = NFTMetadataGenerator(
    collection_name="CyberKeycards",
    base_uri="https://yourproject.com/nft"
)

puzzle = {
    "id": "puzzle_00001",
    "category": "logic",
    "difficulty": 3,
    "puzzle_text": "Test puzzle",
    "solution": "answer",
    "hint": "hint"
}

metadata = generator.generate_metadata(
    token_id=1,
    puzzle=puzzle,
    difficulty_score=7.5
)

print(f"Name: {metadata['name']}")
print(f"Description: {metadata['description']}")
print(f"Attributes: {metadata['attributes']}")
```

### Generate Batch Metadata

```python
from scripts.metadata_generator import NFTMetadataGenerator
import json

# Load puzzles and scores
with open("data/puzzles/batch_001.json", "r") as f:
    puzzles = json.load(f)

with open("data/puzzles/batch_001_scores.json", "r") as f:
    scores_data = json.load(f)

# Extract difficulty scores
difficulty_scores = {
    r["puzzle_id"]: r["difficulty_score"]
    for r in scores_data["results"]
    if r.get("status") == "success"
}

# Generate metadata
generator = NFTMetadataGenerator()
metadata_list = generator.generate_batch(
    puzzles,
    difficulty_scores=difficulty_scores,
    start_token_id=1
)

# Save individual files
for metadata in metadata_list:
    token_id = int(metadata["name"].split("#")[1])
    generator.save_metadata(metadata, token_id, "data/metadata")

# Save batch file
with open("data/metadata/batch_metadata.json", "w") as f:
    json.dump(metadata_list, f, indent=2)
```

---

## Art Generation

### Generate Art Prompt

```python
from scripts.art_pipeline import ArtPipeline
import json

pipeline = ArtPipeline()

# Load metadata
with open("data/metadata/batch_metadata.json", "r") as f:
    metadata_list = json.load(f)

# Generate prompt for first NFT
sample = metadata_list[0]
prompt = pipeline.generate_prompt(sample)

print("Art Prompt:")
print(prompt)
```

### Generate Single Art (Local)

```python
from scripts.art_pipeline import ArtPipeline
import json

pipeline = ArtPipeline(
    model="stabilityai/stable-diffusion-xl-base-1.0",
    output_dir="data/art"
)

# Load metadata
with open("data/metadata/1.json", "r") as f:
    metadata = json.load(f)

# Generate art (requires GPU)
result = pipeline.generate_art(metadata, token_id=1, use_local=True)

if result:
    print(f"Art saved to: {result}")
```

### Batch Art Generation

```python
from scripts.art_pipeline import ArtPipeline
import json

pipeline = ArtPipeline()

# Load metadata
with open("data/metadata/batch_metadata.json", "r") as f:
    metadata_list = json.load(f)

# Generate art for all (requires GPU)
results = pipeline.generate_batch(metadata_list, use_local=True)

print(f"Generated {results['successful']}/{results['total']} art files")
```

---

## Agent Usage

### Natural Language Interface

```python
from agents import NFTOrchestratorAgent

orchestrator = NFTOrchestratorAgent()

# Ask in natural language
result = orchestrator.execute(
    "Generate 100 puzzles across all categories, "
    "test them with AI, and create metadata"
)

print(result["output"])
```

### Direct Agent Calls

```python
from agents import PuzzleGenerationAgent, PuzzleTestingAgent, MetadataGenerationAgent

# Generate puzzles
puzzle_agent = PuzzleGenerationAgent()
puzzles_result = puzzle_agent.generate_batch(
    count=50,
    categories=["logic", "math"],
    difficulty_distribution={1: 0.2, 2: 0.3, 3: 0.5}
)

# Test puzzles
testing_agent = PuzzleTestingAgent()
test_result = testing_agent.test_batch(puzzles_result["puzzles"])

# Generate metadata
metadata_agent = MetadataGenerationAgent()
metadata_result = metadata_agent.generate_batch(
    puzzles_result["puzzles"],
    difficulty_scores={
        r["puzzle_id"]: r["difficulty_score"]
        for r in test_result["results"]
        if r.get("status") == "success"
    }
)
```

### Complete Pipeline with Agents

```python
from agents import NFTOrchestratorAgent

orchestrator = NFTOrchestratorAgent()

# Run complete pipeline
result = orchestrator.run_pipeline(
    puzzle_count=100,
    categories=["logic", "math", "cipher", "pattern", "riddle"],
    difficulty_distribution={1: 0.1, 2: 0.2, 3: 0.4, 4: 0.2, 5: 0.1},
    start_token_id=1,
    generate_art=False,  # Set to True if you have GPU
    use_local_art=False
)

# Access results
print(f"Puzzles: {result['summary']['puzzles_generated']}")
print(f"Tested: {result['summary']['puzzles_tested']}")
print(f"Metadata: {result['summary']['metadata_generated']}")
```

---

## Complete Pipeline

### End-to-End Example

```python
#!/usr/bin/env python3
"""
Complete NFT Pipeline Example
"""

from scripts.puzzle_batch_generator import PuzzleGenerator
from scripts.puzzle_tester import PuzzleTester
from scripts.metadata_generator import NFTMetadataGenerator
import json

# Step 1: Generate puzzles
print("Step 1: Generating puzzles...")
generator = PuzzleGenerator()
puzzles = []
for i in range(100):
    category = ["logic", "math", "cipher"][i % 3]
    difficulty = [1, 2, 3][i % 3]
    puzzle = generator.generate_puzzle(category, difficulty)
    puzzle_dict = puzzle.to_dict()
    puzzle_dict["id"] = f"puzzle_{i+1:05d}"
    puzzles.append(puzzle_dict)

with open("data/puzzles/batch_001.json", "w") as f:
    json.dump(puzzles, f, indent=2)
print(f"✓ Generated {len(puzzles)} puzzles")

# Step 2: Test difficulty (if API key available)
print("\nStep 2: Testing difficulty...")
try:
    tester = PuzzleTester(model="gpt-3.5-turbo")
    test_result = tester.test_batch(puzzles[:10])  # Test first 10
    
    difficulty_scores = {
        r["puzzle_id"]: r["difficulty_score"]
        for r in test_result["results"]
        if r.get("status") == "success"
    }
    
    with open("data/puzzles/batch_001_scores.json", "w") as f:
        json.dump(test_result, f, indent=2)
    print(f"✓ Tested {len(difficulty_scores)} puzzles")
except Exception as e:
    print(f"⚠ Skipping testing: {e}")
    difficulty_scores = None

# Step 3: Generate metadata
print("\nStep 3: Generating metadata...")
meta_generator = NFTMetadataGenerator()
metadata_list = meta_generator.generate_batch(
    puzzles,
    difficulty_scores=difficulty_scores,
    start_token_id=1
)

for metadata in metadata_list:
    token_id = int(metadata["name"].split("#")[1])
    meta_generator.save_metadata(metadata, token_id, "data/metadata")

with open("data/metadata/batch_metadata.json", "w") as f:
    json.dump(metadata_list, f, indent=2)
print(f"✓ Generated {len(metadata_list)} metadata files")

print("\n✅ Pipeline complete!")
print(f"  Puzzles: data/puzzles/batch_001.json")
print(f"  Metadata: data/metadata/batch_metadata.json")
```

---

## Advanced Examples

### Custom Trait Assignment

```python
from scripts.metadata_generator import NFTMetadataGenerator

class CustomMetadataGenerator(NFTMetadataGenerator):
    def _determine_tier(self, difficulty_score):
        # Custom tier logic
        if difficulty_score >= 9:
            return {"name": "Mythic", "rarity": "legendary"}
        elif difficulty_score >= 7:
            return {"name": "Epic", "rarity": "epic"}
        # ... etc
        return super()._determine_tier(difficulty_score)

generator = CustomMetadataGenerator()
# Use as normal
```

### Parallel Processing

```python
from multiprocessing import Pool
from scripts.puzzle_generator import PuzzleGenerator

def generate_puzzle(args):
    category, difficulty = args
    gen = PuzzleGenerator()
    return gen.generate_puzzle(category, difficulty).to_dict()

# Generate 1000 puzzles in parallel
categories = ["logic", "math", "cipher", "pattern", "riddle"]
difficulties = [1, 2, 3, 4, 5]

args_list = [(c, d) for c in categories for d in difficulties for _ in range(40)]

with Pool() as pool:
    puzzles = pool.map(generate_puzzle, args_list)
```

---

**More examples available in the test suite and documentation!**



