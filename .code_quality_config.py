"""
Code Quality Configuration
Standards and best practices for the codebase.
"""

# Type checking
ENABLE_TYPE_HINTS = True
ENABLE_MYPY = True

# Documentation
REQUIRE_DOCSTRINGS = True
DOCSTRING_STYLE = "google"  # Google style docstrings

# Code style
MAX_LINE_LENGTH = 100
MAX_FUNCTION_LENGTH = 50
MAX_CLASS_LENGTH = 500

# Error handling
REQUIRE_ERROR_HANDLING = True
USE_SPECIFIC_EXCEPTIONS = True

# Testing
MIN_TEST_COVERAGE = 80
REQUIRE_UNIT_TESTS = True

# Best practices
NO_MAGIC_NUMBERS = True
NO_HARDCODED_STRINGS = True
USE_CONSTANTS = True
ENABLE_LOGGING = True



