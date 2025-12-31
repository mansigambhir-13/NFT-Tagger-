"""
Validation Utilities
Input validation and data validation functions.
"""

from typing import Dict, List, Any, Optional
from pathlib import Path

from src.constants import (
    PUZZLE_CATEGORIES,
    MIN_DIFFICULTY,
    MAX_DIFFICULTY,
    MIN_DIFFICULTY_SCORE,
    MAX_DIFFICULTY_SCORE,
    ERC721_REQUIRED_FIELDS,
    ERROR_MESSAGES
)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_category(category: str) -> None:
    """
    Validate puzzle category.
    
    Args:
        category: Category to validate
    
    Raises:
        ValidationError: If category is invalid
    """
    if category not in PUZZLE_CATEGORIES:
        raise ValidationError(
            ERROR_MESSAGES["invalid_category"].format(
                category, ", ".join(PUZZLE_CATEGORIES)
            )
        )


def validate_difficulty(difficulty: int) -> None:
    """
    Validate difficulty level.
    
    Args:
        difficulty: Difficulty level to validate
    
    Raises:
        ValidationError: If difficulty is out of range
    """
    if not (MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY):
        raise ValidationError(
            ERROR_MESSAGES["invalid_difficulty"].format(
                difficulty, MIN_DIFFICULTY, MAX_DIFFICULTY
            )
        )


def validate_difficulty_score(score: float) -> None:
    """
    Validate difficulty score.
    
    Args:
        score: Difficulty score to validate
    
    Raises:
        ValidationError: If score is out of range
    """
    if not (MIN_DIFFICULTY_SCORE <= score <= MAX_DIFFICULTY_SCORE):
        raise ValidationError(
            f"Difficulty score {score} must be between "
            f"{MIN_DIFFICULTY_SCORE} and {MAX_DIFFICULTY_SCORE}"
        )


def validate_puzzle(puzzle: Dict[str, Any]) -> None:
    """
    Validate puzzle structure.
    
    Args:
        puzzle: Puzzle dictionary to validate
    
    Raises:
        ValidationError: If puzzle structure is invalid
    """
    required_fields = ["category", "difficulty", "puzzle_text", "solution", "hint"]
    
    for field in required_fields:
        if field not in puzzle:
            raise ValidationError(f"Puzzle missing required field: {field}")
    
    validate_category(puzzle["category"])
    validate_difficulty(puzzle["difficulty"])


def validate_metadata(metadata: Dict[str, Any]) -> None:
    """
    Validate ERC-721 metadata structure.
    
    Args:
        metadata: Metadata dictionary to validate
    
    Raises:
        ValidationError: If metadata structure is invalid
    """
    for field in ERC721_REQUIRED_FIELDS:
        if field not in metadata:
            raise ValidationError(
                f"Metadata missing required ERC-721 field: {field}"
            )
    
    # Validate attributes structure
    if "attributes" in metadata:
        if not isinstance(metadata["attributes"], list):
            raise ValidationError("Metadata 'attributes' must be a list")
        
        for attr in metadata["attributes"]:
            if not isinstance(attr, dict):
                raise ValidationError("Each attribute must be a dictionary")
            if "trait_type" not in attr or "value" not in attr:
                raise ValidationError(
                    "Each attribute must have 'trait_type' and 'value' fields"
                )


def validate_file_path(file_path: Path, must_exist: bool = True) -> None:
    """
    Validate file path.
    
    Args:
        file_path: Path to validate
        must_exist: Whether file must exist
    
    Raises:
        ValidationError: If path is invalid
    """
    if must_exist and not file_path.exists():
        raise ValidationError(
            ERROR_MESSAGES["file_not_found"].format(file_path)
        )


def validate_config_path(config_path: Path) -> None:
    """
    Validate configuration file path.
    
    Args:
        config_path: Config file path to validate
    
    Raises:
        ValidationError: If config file doesn't exist
    """
    if not config_path.exists():
        raise ValidationError(
            ERROR_MESSAGES["config_not_found"].format(config_path)
        )


def validate_token_id(token_id: int) -> None:
    """
    Validate token ID.
    
    Args:
        token_id: Token ID to validate
    
    Raises:
        ValidationError: If token ID is invalid
    """
    if token_id < 1:
        raise ValidationError("Token ID must be greater than 0")


def validate_difficulty_distribution(distribution: Dict[int, float]) -> None:
    """
    Validate difficulty distribution probabilities.
    
    Args:
        distribution: Dictionary mapping difficulty to probability
    
    Raises:
        ValidationError: If distribution is invalid
    """
    total = sum(distribution.values())
    if abs(total - 1.0) > 0.01:  # Allow small floating point errors
        raise ValidationError(
            f"Difficulty distribution probabilities must sum to 1.0, got {total}"
        )
    
    for difficulty, prob in distribution.items():
        validate_difficulty(difficulty)
        if not (0.0 <= prob <= 1.0):
            raise ValidationError(
                f"Probability for difficulty {difficulty} must be between 0 and 1, got {prob}"
            )



