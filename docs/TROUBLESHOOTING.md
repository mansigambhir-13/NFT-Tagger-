# Troubleshooting Guide

Common issues and solutions for the NFT pipeline.

## General Issues

### Import Errors

**Problem:** `ModuleNotFoundError` when running scripts

**Solution:**
```bash
# Ensure you're in the project root
cd "C:\Users\LENOVO\Desktop\AI NFT"

# Install dependencies
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

### Configuration Errors

**Problem:** Scripts can't find config files

**Solution:**
```bash
# Verify config files exist
ls config/
# Should show: puzzle_config.yaml, traits_config.yaml

# Check current directory
pwd
# Should be project root
```

---

## Puzzle Generation Issues

### No Puzzles Generated

**Problem:** `puzzle_generator.py` produces empty output

**Solution:**
```python
# Check config file
from pathlib import Path
import yaml

config_path = Path("config/puzzle_config.yaml")
if not config_path.exists():
    print("Config file missing!")
    
with open(config_path) as f:
    config = yaml.safe_load(f)
    print(f"Categories: {config.get('categories', {})}")
```

### Invalid Puzzle Format

**Problem:** Generated puzzles missing required fields

**Solution:**
```python
# Validate puzzle structure
required_fields = ["category", "difficulty", "puzzle_text", "solution", "hint"]

puzzle = generator.generate_puzzle("logic", 3)
for field in required_fields:
    assert field in puzzle.to_dict(), f"Missing: {field}"
```

---

## API/Agent Issues

### OpenAI API Errors

**Problem:** `OPENAI_API_KEY not found` or API errors

**Solution:**
```bash
# Check environment variable
echo $OPENAI_API_KEY  # Linux/Mac
echo %OPENAI_API_KEY%  # Windows

# Set in .env file
echo "OPENAI_API_KEY=your_key_here" >> .env

# Verify key is valid
python -c "from openai import OpenAI; client = OpenAI(); print('OK')"
```

### Agent Initialization Fails

**Problem:** Agents fail to initialize

**Solution:**
```python
# Check dependencies
import langchain
import langchain_openai
print("Dependencies OK")

# Test with minimal config
from agents import PuzzleGenerationAgent
agent = PuzzleGenerationAgent(model="gpt-3.5-turbo")
print("Agent initialized")
```

### Agent Tools Not Working

**Problem:** Agent can't find or use tools

**Solution:**
```python
# Verify tools are accessible
from agents.tools import PuzzleGenerationTools

tools = PuzzleGenerationTools()
puzzle = tools.generate_single_puzzle("logic", 3)
assert puzzle is not None
```

---

## Testing Issues

### Test Suite Fails

**Problem:** `test_pipeline.py` shows errors

**Solution:**
```bash
# Run with verbose output
python test_pipeline.py --skip-api -v

# Check specific test
python -c "
from test_pipeline import test_puzzle_generation
test_puzzle_generation()
"
```

### Missing Test Data

**Problem:** Tests fail because files don't exist

**Solution:**
```bash
# Generate test data first
python scripts/puzzle_batch_generator.py --count 10 --output data/puzzles/test_batch.json

# Then run tests
python test_pipeline.py --skip-api
```

---

## Metadata Generation Issues

### Invalid ERC-721 Format

**Problem:** Metadata doesn't match ERC-721 standard

**Solution:**
```python
# Validate metadata
required_fields = ["name", "description", "image", "attributes"]

metadata = generator.generate_metadata(1, puzzle)
for field in required_fields:
    assert field in metadata, f"Missing: {field}"

# Check attributes format
for attr in metadata["attributes"]:
    assert "trait_type" in attr
    assert "value" in attr
```

### Missing Traits

**Problem:** Generated metadata missing expected traits

**Solution:**
```python
# Check trait config
import yaml
with open("config/traits_config.yaml") as f:
    traits = yaml.safe_load(f)
    print(f"Factions: {traits.get('factions', [])}")
    print(f"Tiers: {traits.get('tiers', [])}")
```

---

## Art Generation Issues

### GPU Not Available

**Problem:** Local art generation fails

**Solution:**
```python
# Check CUDA availability
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")

# Use CPU fallback
pipeline = ArtPipeline()
# Will use CPU if GPU not available (slower)
```

### Model Download Fails

**Problem:** Can't download Stable Diffusion model

**Solution:**
```bash
# Manual download
huggingface-cli download stabilityai/stable-diffusion-xl-base-1.0

# Or use smaller model
pipeline = ArtPipeline(model="runwayml/stable-diffusion-v1-5")
```

---

## File System Issues

### Permission Errors

**Problem:** Can't write to data directories

**Solution:**
```bash
# Create directories manually
mkdir -p data/puzzles
mkdir -p data/metadata
mkdir -p data/art

# Check permissions
ls -la data/
```

### Path Issues (Windows)

**Problem:** Path separators cause issues

**Solution:**
```python
# Use Path objects
from pathlib import Path

output_dir = Path("data/puzzles")
output_dir.mkdir(parents=True, exist_ok=True)
file_path = output_dir / "batch_001.json"
```

---

## Performance Issues

### Slow Puzzle Generation

**Problem:** Batch generation takes too long

**Solution:**
```python
# Use multiprocessing
from multiprocessing import Pool

def generate_puzzle(args):
    category, difficulty = args
    return generator.generate_puzzle(category, difficulty)

with Pool() as pool:
    puzzles = pool.map(generate_puzzle, [(c, d) for c in categories for d in difficulties])
```

### Memory Issues

**Problem:** Out of memory during batch processing

**Solution:**
```python
# Process in chunks
batch_size = 100
for i in range(0, total_count, batch_size):
    batch = generate_batch(batch_size)
    save_batch(batch, f"batch_{i//batch_size:03d}.json")
    del batch  # Free memory
```

---

## Debugging Tips

### Enable Verbose Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Now run your script
```

### Test Individual Components

```python
# Test puzzle generator
from puzzle_generator import PuzzleGenerator
gen = PuzzleGenerator()
puzzle = gen.generate_puzzle("logic", 3)
print(puzzle.to_dict())

# Test metadata generator
from metadata_generator import NFTMetadataGenerator
meta_gen = NFTMetadataGenerator()
metadata = meta_gen.generate_metadata(1, puzzle.to_dict())
print(metadata)
```

### Validate JSON Output

```python
import json

# Load and validate
with open("data/puzzles/batch_001.json") as f:
    data = json.load(f)
    assert isinstance(data, list)
    for item in data:
        assert "category" in item
        assert "puzzle_text" in item
```

---

## Getting Help

### Check Logs

```bash
# Look for error messages
python script.py 2>&1 | tee error.log

# Check specific errors
grep -i error error.log
```

### Verify Installation

```bash
# Check Python version
python --version  # Should be 3.10+

# Check installed packages
pip list | grep -E "langchain|openai|yaml"

# Reinstall if needed
pip install -r requirements.txt --upgrade
```

### Test Environment

```python
# Run environment check
import sys
print(f"Python: {sys.version}")
print(f"Platform: {sys.platform}")

try:
    import yaml
    print("✓ PyYAML installed")
except ImportError:
    print("✗ PyYAML missing")

try:
    from openai import OpenAI
    print("✓ OpenAI installed")
except ImportError:
    print("✗ OpenAI missing")
```

---

## Common Error Messages

### "Config file not found"
- **Fix:** Ensure `config/puzzle_config.yaml` exists
- **Check:** Run from project root directory

### "OPENAI_API_KEY not found"
- **Fix:** Set in `.env` file or environment
- **Check:** `python -c "import os; print(os.getenv('OPENAI_API_KEY'))"`

### "No module named 'agents'"
- **Fix:** Run from project root, check `agents/__init__.py` exists
- **Check:** `python -c "import sys; sys.path.insert(0, '.'); from agents import PuzzleGenerationAgent"`

### "Invalid JSON format"
- **Fix:** Validate JSON files with `json.load()` before use
- **Check:** Use JSON validator online

---

**Still having issues?** Check the test suite output for specific error messages.



