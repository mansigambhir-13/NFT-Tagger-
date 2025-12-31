"""
Custom Exceptions
Project-specific exception classes for better error handling.
"""


class PuzzleGenerationError(Exception):
    """Base exception for puzzle generation errors."""
    pass


class PuzzleCategoryError(PuzzleGenerationError):
    """Raised when an invalid puzzle category is specified."""
    pass


class PuzzleDifficultyError(PuzzleGenerationError):
    """Raised when an invalid difficulty level is specified."""
    pass


class MetadataGenerationError(Exception):
    """Base exception for metadata generation errors."""
    pass


class ERC721ComplianceError(MetadataGenerationError):
    """Raised when metadata doesn't meet ERC-721 requirements."""
    pass


class ArtGenerationError(Exception):
    """Base exception for art generation errors."""
    pass


class APIConnectionError(Exception):
    """Raised when API connection fails."""
    pass


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


class FileOperationError(Exception):
    """Raised when file operations fail."""
    pass



