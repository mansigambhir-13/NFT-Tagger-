# Agent Usage Guide

Complete guide to using Strands/LangChain agents for the NFT pipeline.

## Overview

The system uses LangChain-based agents (similar to Strands framework) to automate puzzle generation, testing, metadata creation, and art generation.

## Available Agents

### 1. PuzzleGenerationAgent

Generates puzzles automatically with natural language or direct calls.

**Python Usage:**
```python
from agents import PuzzleGenerationAgent

agent = PuzzleGenerationAgent()

# Natural language
result = agent.generate("Generate 100 logic puzzles with difficulty 3")

# Direct method
puzzles = agent.generate_batch(
    count=100,
    categories=["logic", "math"],
    difficulty_distribution={1: 0.2, 2: 0.2, 3: 0.4, 4: 0.15, 5: 0.05}
)
```

**CLI Usage:**
```bash
python run_agent.py generate-puzzles --count 100 --categories "logic,math"
```

### 2. PuzzleTestingAgent

Tests puzzles with AI to measure difficulty scores.

**Python Usage:**
```python
from agents import PuzzleTestingAgent

agent = PuzzleTestingAgent(test_model="gpt-4")

# Test single puzzle
result = agent.test_single(puzzle_dict)
print(f"Difficulty: {result['difficulty_score']}/10")

# Test batch
results = agent.test_batch(puzzles_list, output_file="scores.json")
```

**CLI Usage:**
```bash
python run_agent.py test-puzzles --puzzle-file data/puzzles/batch_001.json
```

### 3. MetadataGenerationAgent

Generates ERC-721 compliant NFT metadata.

**Python Usage:**
```python
from agents import MetadataGenerationAgent

agent = MetadataGenerationAgent(
    collection_name="CyberKeycards",
    base_uri="https://yourproject.com/nft"
)

# Generate single
metadata = agent.generate_single(token_id=1, puzzle=puzzle_dict, difficulty_score=7.5)

# Generate batch
result = agent.generate_batch(
    puzzles=puzzles_list,
    difficulty_scores=scores_dict,
    start_token_id=1,
    output_dir="./data/metadata"
)
```

**CLI Usage:**
```bash
python run_agent.py generate-metadata \
  --puzzle-file data/puzzles/batch_001.json \
  --scores-file data/puzzles/scores.json
```

### 4. ArtGenerationAgent (Optional)

Generates art assets from metadata.

**Python Usage:**
```python
from agents import ArtGenerationAgent

agent = ArtGenerationAgent()

# Generate prompt
prompt = agent.generate_prompt(metadata_dict)

# Generate single
result = agent.generate_single(metadata_dict, token_id=1, use_local=True)

# Generate batch
results = agent.generate_batch(metadata_list, use_local=True)
```

**CLI Usage:**
```bash
python run_agent.py generate-art --metadata-file data/metadata/batch.json --use-local
```

### 5. NFTOrchestratorAgent

Main orchestrator that coordinates all agents.

**Python Usage:**
```python
from agents import NFTOrchestratorAgent

orchestrator = NFTOrchestratorAgent()

# Natural language orchestration
result = orchestrator.execute(
    "Generate 100 puzzles, test them with AI, create metadata, and generate art"
)

# Direct pipeline execution
result = orchestrator.run_pipeline(
    puzzle_count=100,
    categories=["logic", "math", "cipher"],
    generate_art=True,
    use_local_art=False
)
```

**CLI Usage:**
```bash
# Natural language
python run_agent.py orchestrate --request "Generate 100 puzzles and test them"

# Complete pipeline
python run_agent.py pipeline --count 100 --generate-art
```

## Natural Language Examples

The agents support natural language requests:

```python
orchestrator = NFTOrchestratorAgent()

# Generate puzzles
orchestrator.execute("Create 50 logic puzzles with medium difficulty")

# Test puzzles
orchestrator.execute("Test all puzzles in data/puzzles/batch_001.json")

# Generate metadata
orchestrator.execute("Create metadata for 100 puzzles starting at token ID 1")

# Full pipeline
orchestrator.execute(
    "Generate 1000 puzzles across all categories, "
    "test them, create metadata, and generate art"
)
```

## Agent Tools

Each agent has access to specific tools:

### PuzzleGenerationAgent Tools
- `generate_single_puzzle` - Generate one puzzle
- `generate_batch_puzzles` - Generate multiple puzzles

### PuzzleTestingAgent Tools
- `test_single_puzzle` - Test one puzzle
- `test_batch_puzzles` - Test multiple puzzles

### MetadataGenerationAgent Tools
- `generate_metadata` - Generate single metadata
- `generate_batch_metadata` - Generate batch metadata

### ArtGenerationAgent Tools
- `generate_art_prompt` - Create art prompt
- `generate_single_art` - Generate single art
- `generate_batch_art` - Generate batch art

## Configuration

Agents can be configured with different models:

```python
# Use GPT-3.5 for faster/cheaper operations
agent = PuzzleGenerationAgent(model="gpt-3.5-turbo")

# Use GPT-4 for better quality
agent = PuzzleGenerationAgent(model="gpt-4")

# Custom API key
agent = PuzzleGenerationAgent(openai_api_key="your-key")
```

## Error Handling

Agents handle errors gracefully:

```python
try:
    result = agent.generate("Generate puzzles")
except ValueError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Execution error: {e}")
```

## Best Practices

1. **Use Orchestrator for Complete Pipelines**
   - Single agent coordinates everything
   - Better error handling
   - Progress tracking

2. **Use Individual Agents for Specific Tasks**
   - More control
   - Better for debugging
   - Easier to integrate

3. **Cache Results**
   - Save puzzle/test results
   - Reuse for metadata generation
   - Avoid redundant API calls

4. **Monitor API Usage**
   - Agents use OpenAI API
   - Track costs
   - Use GPT-3.5 for testing

## Integration Example

```python
from agents import NFTOrchestratorAgent
import json

# Initialize
orchestrator = NFTOrchestratorAgent()

# Generate and test
result = orchestrator.run_pipeline(
    puzzle_count=100,
    categories=["logic", "math"],
    generate_art=False
)

# Save results
with open("pipeline_result.json", "w") as f:
    json.dump(result, f, indent=2)

# Extract metadata for smart contract
metadata_list = result["metadata"]["metadata"]
print(f"Generated {len(metadata_list)} NFTs ready for minting")
```

