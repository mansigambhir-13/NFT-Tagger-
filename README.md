# 🧩 Puzzle-Based NFT AI Pipeline (Strands Agents)

**AI Developer Scope Only** - Automated puzzle generation, difficulty benchmarking, metadata generation, and optional art pipeline using AI agents.

## 🎯 Your Responsibilities

You are ONLY responsible for:
- ✅ Puzzle generation pipeline (automated via agents)
- ✅ NFT art + trait generation automation
- ✅ Metadata text generation (automated via agents)
- ✅ Difficulty benchmarking using AI (automated via agents)
- ✅ Optional: Model fine-tuning for consistent art style

**NOT responsible for:** Blockchain, backend, minting site, payments, or gamification logic.

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your OpenAI API key
```

### Using Agents (Recommended)

```bash
# Run complete pipeline with natural language
python run_agent.py pipeline --count 100 --categories "logic,math,cipher"

# Or use individual agents
python run_agent.py generate-puzzles --count 100
python run_agent.py test-puzzles --puzzle-file data/puzzles/batch_001.json
python run_agent.py generate-metadata --puzzle-file data/puzzles/batch_001.json
```

### Using Direct Scripts

```bash
# Generate puzzles
python scripts/puzzle_generator.py --count 100 --category logic

# Test puzzle difficulty with AI
python scripts/puzzle_tester.py --puzzle-file data/puzzles/batch_1.json

# Generate metadata for NFTs
python scripts/metadata_generator.py --puzzles data/puzzles/batch_1.json
```

## 🤖 Agent Architecture

The system uses **LangChain-based agents** (similar to Strands) to automate the entire pipeline:

### Available Agents

1. **PuzzleGenerationAgent** - Generates puzzles automatically
2. **PuzzleTestingAgent** - Tests puzzles with AI to measure difficulty
3. **MetadataGenerationAgent** - Creates NFT metadata with traits
4. **ArtGenerationAgent** - Generates art assets (optional)
5. **NFTOrchestratorAgent** - Coordinates the entire pipeline

### Agent Usage Examples

```python
from agents import PuzzleGenerationAgent, NFTOrchestratorAgent

# Natural language interface
orchestrator = NFTOrchestratorAgent()
result = orchestrator.execute(
    "Generate 100 puzzles, test them, and create metadata"
)

# Direct method calls
puzzle_agent = PuzzleGenerationAgent()
puzzles = puzzle_agent.generate_batch(count=100, categories=["logic", "math"])
```

## 📁 Project Structure

```
AI NFT/
├── agents/                      # Strands/LangChain agents
│   ├── puzzle_generation_agent.py
│   ├── puzzle_testing_agent.py
│   ├── metadata_generation_agent.py
│   ├── art_generation_agent.py
│   ├── orchestrator_agent.py
│   └── tools.py                 # Agent tools
├── scripts/                     # Direct scripts (non-agent)
│   ├── puzzle_generator.py
│   ├── puzzle_tester.py
│   ├── puzzle_batch_generator.py
│   ├── metadata_generator.py
│   └── art_pipeline.py
├── config/
│   ├── puzzle_config.yaml
│   └── traits_config.yaml
├── data/
│   ├── puzzles/
│   ├── metadata/
│   └── art/
├── run_agent.py                 # Main agent entry point
└── requirements.txt
```

## 🧱 Deliverables

### 1️⃣ Puzzle Generation Service (Agent-Powered)

**Agent:** `PuzzleGenerationAgent`

```bash
# Natural language
python run_agent.py orchestrate --request "Generate 50 logic puzzles with difficulty 3"

# Direct
python run_agent.py generate-puzzles --count 100 --categories "logic,math"
```

**Output Format:**
```json
{
  "category": "cipher",
  "difficulty": 3,
  "puzzle_text": "Decode this...",
  "solution": "SECRETCODE",
  "hint": "Think Caesar"
}
```

### 2️⃣ AI Difficulty Benchmarking (Agent-Powered)

**Agent:** `PuzzleTestingAgent`

```bash
python run_agent.py test-puzzles --puzzle-file data/puzzles/batch_001.json
```

**Output:** Difficulty scores (0-10) for backend integration

### 3️⃣ NFT Trait + Lore Generator (Agent-Powered)

**Agent:** `MetadataGenerationAgent`

```bash
python run_agent.py generate-metadata \
  --puzzle-file data/puzzles/batch_001.json \
  --scores-file data/puzzles/scores.json
```

**Output:** ERC-721 compliant metadata JSON

### 4️⃣ AI Art Pipeline (Optional, Agent-Powered)

**Agent:** `ArtGenerationAgent`

```bash
python run_agent.py generate-art --metadata-file data/metadata/batch.json --use-local
```

## 📊 Complete Pipeline Example

```bash
# Run everything with one command
python run_agent.py pipeline \
  --count 1000 \
  --categories "logic,math,cipher,pattern,riddle" \
  --generate-art
```

This will:
1. ✅ Generate 1000 puzzles
2. ✅ Test them with AI
3. ✅ Generate metadata
4. ✅ Generate art (if flag set)

## 🔧 Configuration

### Environment Variables (.env)

```bash
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here  # Optional
DIFFICULTY_TEST_MODEL=gpt-4
COLLECTION_NAME=CyberKeycards
BASE_URI=https://yourproject.com/nft
```

## 📖 Documentation

- [Setup Guide](./docs/SETUP.md)
- [API Reference](./docs/API.md)
- [Puzzle Guide](./docs/PUZZLES.md)
- [Agent Usage](./docs/AGENTS.md)

## 🎯 Agent vs Script Usage

**Use Agents when:**
- You want natural language control
- You need intelligent orchestration
- You want automated decision-making
- You prefer high-level automation

**Use Scripts when:**
- You need precise control
- You're integrating into other systems
- You want deterministic behavior
- You prefer low-level access

Both approaches produce the same output - choose based on your needs!

---

**Built for AI developers only - no blockchain/webapp code included**
