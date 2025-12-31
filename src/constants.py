"""
Constants and Configuration
Centralized constants to avoid magic numbers and hardcoded strings.
"""

from pathlib import Path
from typing import Dict, List

# File paths
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
AGENTS_DIR = PROJECT_ROOT / "agents"

# Config file paths
PUZZLE_CONFIG_PATH = CONFIG_DIR / "puzzle_config.yaml"
TRAITS_CONFIG_PATH = CONFIG_DIR / "traits_config.yaml"

# Data directory paths
PUZZLES_DIR = DATA_DIR / "puzzles"
METADATA_DIR = DATA_DIR / "metadata"
ART_DIR = DATA_DIR / "art"

# Puzzle categories
PUZZLE_CATEGORIES: List[str] = ["logic", "math", "cipher", "pattern", "riddle"]

# Difficulty levels
MIN_DIFFICULTY: int = 1
MAX_DIFFICULTY: int = 5
DIFFICULTY_LEVELS: List[int] = [1, 2, 3, 4, 5]

# Difficulty score ranges
MIN_DIFFICULTY_SCORE: float = 0.0
MAX_DIFFICULTY_SCORE: float = 10.0

# Default values
DEFAULT_COLLECTION_NAME: str = "CyberKeycards"
DEFAULT_BASE_URI: str = "https://yourproject.com/nft"
DEFAULT_MODEL: str = "gpt-4"
DEFAULT_TEMPERATURE: float = 0.7
DEFAULT_BATCH_SIZE: int = 100

# API timeouts
DEFAULT_API_TIMEOUT: int = 60
PUZZLE_TEST_TIMEOUT: int = 60

# File naming
PUZZLE_ID_FORMAT: str = "puzzle_{:05d}"
TOKEN_ID_FORMAT: str = "{:04d}"
BATCH_FILE_FORMAT: str = "batch_{:03d}.json"

# Metadata field names
METADATA_FIELDS: Dict[str, str] = {
    "name": "name",
    "description": "description",
    "image": "image",
    "external_url": "external_url",
    "attributes": "attributes",
    "properties": "properties"
}

# Attribute types
ATTRIBUTE_TYPES: Dict[str, str] = {
    "faction": "Faction",
    "tier": "Tier",
    "category": "Category",
    "difficulty": "Difficulty",
    "perk": "Perk",
    "rarity_score": "Rarity Score",
    "ai_difficulty": "AI Difficulty Score"
}

# ERC-721 required fields
ERC721_REQUIRED_FIELDS: List[str] = [
    "name",
    "description",
    "image",
    "attributes"
]

# Error messages
ERROR_MESSAGES: Dict[str, str] = {
    "config_not_found": "Configuration file not found: {}",
    "invalid_category": "Invalid puzzle category: {}. Must be one of: {}",
    "invalid_difficulty": "Invalid difficulty level: {}. Must be between {} and {}",
    "api_key_missing": "API key not found. Set {} in environment or .env file",
    "file_not_found": "File not found: {}",
    "invalid_json": "Invalid JSON format in file: {}",
    "metadata_invalid": "Generated metadata does not meet ERC-721 requirements"
}

# Logging
LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"



