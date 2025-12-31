# Code Quality Guide

Complete guide to maintaining code quality, cleanliness, and best practices.

## Table of Contents

1. [Code Standards](#code-standards)
2. [Type Hints](#type-hints)
3. [Documentation](#documentation)
4. [Error Handling](#error-handling)
5. [Testing](#testing)
6. [Code Organization](#code-organization)
7. [Performance](#performance)
8. [Security](#security)

---

## Code Standards

### Python Style Guide

We follow **PEP 8** with some modifications:

- **Line Length**: 100 characters (not 79)
- **Indentation**: 4 spaces
- **Imports**: Grouped (stdlib, third-party, local)
- **Naming**:
  - Classes: `PascalCase`
  - Functions/Variables: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
  - Private: `_leading_underscore`

### Code Formatting

```bash
# Format code
black scripts/ agents/ src/ --line-length=100

# Sort imports
isort scripts/ agents/ src/ --profile=black

# Or use Makefile
make format
```

---

## Type Hints

### Required Type Hints

**All functions must have type hints:**

```python
# ✅ Good
def generate_puzzle(
    category: str,
    difficulty: int,
    seed: Optional[int] = None
) -> Puzzle:
    """Generate a puzzle."""
    pass

# ❌ Bad
def generate_puzzle(category, difficulty, seed=None):
    """Generate a puzzle."""
    pass
```

### Type Checking

```bash
# Run type checking
mypy scripts/ agents/ src/ --ignore-missing-imports

# Or use Makefile
make type-check
```

---

## Documentation

### Docstring Format

Use **Google-style docstrings:**

```python
def generate_puzzle(
    self,
    category: str,
    difficulty: int
) -> Puzzle:
    """
    Generate a puzzle of specified category and difficulty.
    
    Args:
        category: Puzzle category (logic, math, cipher, pattern, riddle)
        difficulty: Difficulty level (1-5)
    
    Returns:
        Puzzle object with text, solution, and hint
    
    Raises:
        PuzzleCategoryError: If category is invalid
        PuzzleDifficultyError: If difficulty is out of range
    
    Example:
        >>> generator = PuzzleGenerator()
        >>> puzzle = generator.generate_puzzle("logic", 3)
        >>> print(puzzle.puzzle_text)
    """
    pass
```

### Class Documentation

```python
class PuzzleGenerator:
    """
    Generate puzzles in various categories.
    
    This class handles puzzle generation across multiple categories
    and difficulty levels, with proper error handling and validation.
    
    Attributes:
        config: Configuration dictionary loaded from YAML
        config_path: Path to configuration file
    
    Example:
        >>> generator = PuzzleGenerator()
        >>> puzzle = generator.generate_puzzle("logic", 3)
    """
    pass
```

---

## Error Handling

### Use Specific Exceptions

```python
# ✅ Good
from src.utils.exceptions import PuzzleCategoryError

if category not in VALID_CATEGORIES:
    raise PuzzleCategoryError(f"Invalid category: {category}")

# ❌ Bad
if category not in VALID_CATEGORIES:
    raise ValueError(f"Invalid category: {category}")
```

### Exception Chaining

```python
# ✅ Good
try:
    config = yaml.safe_load(f)
except yaml.YAMLError as e:
    raise ConfigurationError(f"Error parsing config: {e}") from e

# ❌ Bad
try:
    config = yaml.safe_load(f)
except Exception as e:
    raise ConfigurationError(str(e))  # Loses original traceback
```

### Error Messages

```python
# ✅ Good - Clear, actionable
raise ValidationError(
    f"Difficulty {difficulty} must be between "
    f"{MIN_DIFFICULTY} and {MAX_DIFFICULTY}"
)

# ❌ Bad - Vague
raise ValidationError("Invalid difficulty")
```

---

## Testing

### Test Structure

```python
import pytest
from src.utils.exceptions import PuzzleCategoryError

class TestPuzzleGenerator:
    """Test puzzle generation."""
    
    def test_valid_category(self):
        """Test valid category generates puzzle."""
        generator = PuzzleGenerator()
        puzzle = generator.generate_puzzle("logic", 3)
        assert puzzle.category == "logic"
    
    def test_invalid_category(self):
        """Test invalid category raises error."""
        generator = PuzzleGenerator()
        with pytest.raises(PuzzleCategoryError):
            generator.generate_puzzle("invalid", 3)
```

### Test Coverage

```bash
# Run tests with coverage
pytest tests/ --cov=scripts --cov=agents --cov-report=html

# Minimum coverage: 80%
```

---

## Code Organization

### File Structure

```
scripts/
├── puzzle_generator.py      # Single responsibility
├── puzzle_tester.py         # Single responsibility
└── metadata_generator.py    # Single responsibility

src/
├── constants.py             # Shared constants
└── utils/
    ├── logger.py           # Logging utilities
    ├── validators.py       # Validation functions
    └── exceptions.py       # Custom exceptions
```

### Import Organization

```python
# 1. Standard library
import json
from pathlib import Path
from typing import Dict, Optional

# 2. Third-party
import yaml
import click
from dotenv import load_dotenv

# 3. Local imports
from src.constants import PUZZLE_CATEGORIES
from src.utils.validators import validate_category
```

---

## Constants & Configuration

### Use Constants

```python
# ✅ Good
from src.constants import MIN_DIFFICULTY, MAX_DIFFICULTY

if not (MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY):
    raise ValidationError("Invalid difficulty")

# ❌ Bad
if not (1 <= difficulty <= 5):  # Magic numbers
    raise ValidationError("Invalid difficulty")
```

### Configuration Files

```python
# ✅ Good - Load from config
config_path = Path("config/puzzle_config.yaml")
with open(config_path, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

# ❌ Bad - Hardcoded
categories = ["logic", "math", "cipher"]  # Hardcoded
```

---

## Logging

### Use Logging, Not Print

```python
# ✅ Good
from src.utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Generated puzzle successfully")
logger.debug(f"Puzzle details: {puzzle.to_dict()}")
logger.error(f"Error generating puzzle: {e}", exc_info=True)

# ❌ Bad
print("Generated puzzle")  # Not configurable
```

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages
- **WARNING**: Warning messages
- **ERROR**: Error messages
- **CRITICAL**: Critical errors

---

## Validation

### Input Validation

```python
# ✅ Good
from src.utils.validators import validate_category, validate_difficulty

def generate_puzzle(self, category: str, difficulty: int):
    validate_category(category)
    validate_difficulty(difficulty)
    # ... rest of code

# ❌ Bad
def generate_puzzle(self, category: str, difficulty: int):
    if category not in ["logic", "math"]:  # Inline validation
        raise ValueError("Invalid")
    # ... rest of code
```

### Data Validation

```python
# ✅ Good
@dataclass
class Puzzle:
    def validate(self) -> None:
        """Validate puzzle data."""
        validate_category(self.category)
        validate_difficulty(self.difficulty)
        if not self.puzzle_text:
            raise ValidationError("Puzzle text cannot be empty")
```

---

## Performance

### Avoid Unnecessary Operations

```python
# ✅ Good - Cache config
class PuzzleGenerator:
    def __init__(self):
        self._config = None
    
    @property
    def config(self):
        if self._config is None:
            self._config = self._load_config()
        return self._config

# ❌ Bad - Load every time
def generate_puzzle(self):
    config = yaml.safe_load(open("config.yaml"))  # File I/O every call
```

### Use Generators for Large Datasets

```python
# ✅ Good
def generate_puzzles(count: int):
    for i in range(count):
        yield generate_puzzle(category, difficulty)

# ❌ Bad
def generate_puzzles(count: int):
    puzzles = []
    for i in range(count):
        puzzles.append(generate_puzzle(category, difficulty))
    return puzzles  # All in memory
```

---

## Security

### File Operations

```python
# ✅ Good - Validate paths
from pathlib import Path

def load_file(file_path: str):
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    # Validate it's within project directory
    if not path.resolve().is_relative_to(PROJECT_ROOT):
        raise SecurityError("Path outside project directory")
    return path.read_text()

# ❌ Bad - No validation
def load_file(file_path: str):
    return open(file_path).read()  # Path traversal risk
```

### API Keys

```python
# ✅ Good - Environment variables
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ConfigurationError("OPENAI_API_KEY not set")

# ❌ Bad - Hardcoded
api_key = "sk-..."  # Never commit!
```

---

## Code Review Checklist

### Before Committing

- [ ] Type hints on all functions
- [ ] Docstrings for all public functions/classes
- [ ] Error handling with specific exceptions
- [ ] Input validation
- [ ] No magic numbers (use constants)
- [ ] Logging instead of print
- [ ] File encoding specified (utf-8)
- [ ] Tests written/updated
- [ ] Code formatted (black, isort)
- [ ] No hardcoded secrets

### Code Quality Checks

```bash
# Run all checks
make quality

# Individual checks
make format      # Format code
make lint        # Run linters
make type-check  # Type checking
make test        # Run tests
```

---

## Best Practices Summary

1. **Type Hints**: Always use type hints
2. **Docstrings**: Document all public APIs
3. **Constants**: No magic numbers/strings
4. **Validation**: Validate all inputs
5. **Error Handling**: Specific exceptions
6. **Logging**: Use logger, not print
7. **Testing**: Write tests for new code
8. **DRY**: Don't repeat yourself
9. **SOLID**: Follow SOLID principles
10. **Security**: Validate paths, use env vars

---

## Tools & Automation

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Hooks run automatically on commit
```

### CI/CD Integration

```yaml
# .github/workflows/quality.yml
name: Code Quality
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run quality checks
        run: make quality
```

---

## Quick Reference

### Common Patterns

```python
# Type hints
def function(param: str) -> Dict[str, Any]:
    pass

# Optional parameters
def function(param: Optional[int] = None) -> None:
    pass

# Validation
validate_category(category)
validate_difficulty(difficulty)

# Logging
logger.info("Message")
logger.error("Error", exc_info=True)

# Error handling
try:
    result = operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    raise CustomError("User-friendly message") from e
```

---

**Remember:** Clean, maintainable code is easier to debug, test, and extend!

