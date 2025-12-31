# Code Standards & Best Practices

Quick reference for code quality standards.

## ✅ Code Quality Checklist

### Type Hints
- [x] All function parameters have type hints
- [x] All return types specified
- [x] Optional parameters use `Optional[T]`
- [x] Complex types use `typing` module

### Documentation
- [x] All public functions have docstrings
- [x] All classes have docstrings
- [x] Google-style docstring format
- [x] Args, Returns, Raises sections included
- [x] Examples provided where helpful

### Error Handling
- [x] Specific exceptions used (not generic Exception)
- [x] Exception chaining with `from e`
- [x] Clear, actionable error messages
- [x] Validation before operations

### Code Organization
- [x] Constants in `src/constants.py`
- [x] Utilities in `src/utils/`
- [x] Single responsibility per class
- [x] DRY principle followed

### File Operations
- [x] Explicit encoding (utf-8)
- [x] Path validation
- [x] Proper error handling
- [x] Context managers used

### Logging
- [x] Logger used instead of print
- [x] Appropriate log levels
- [x] Structured logging
- [x] Error logging with exc_info

---

## 📋 Quick Reference

### Function Template

```python
def function_name(
    param1: str,
    param2: int,
    optional_param: Optional[float] = None
) -> Dict[str, Any]:
    """
    Brief description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        optional_param: Description of optional param
    
    Returns:
        Description of return value
    
    Raises:
        SpecificError: When this error occurs
    
    Example:
        >>> result = function_name("test", 42)
        >>> print(result)
    """
    # Validation
    if not param1:
        raise ValueError("param1 cannot be empty")
    
    # Implementation
    try:
        result = do_something()
        logger.info("Operation successful")
        return result
    except SpecificError as e:
        logger.error(f"Operation failed: {e}", exc_info=True)
        raise CustomError("User-friendly message") from e
```

### Class Template

```python
class MyClass:
    """
    Class description.
    
    Attributes:
        attr1: Description of attr1
        attr2: Description of attr2
    """
    
    def __init__(self, param: str):
        """
        Initialize class.
        
        Args:
            param: Description of param
        
        Raises:
            ValidationError: If param is invalid
        """
        if not param:
            raise ValidationError("param cannot be empty")
        self.attr1 = param
```

---

## 🔧 Tools

### Format Code
```bash
black scripts/ agents/ src/ --line-length=100
isort scripts/ agents/ src/ --profile=black
```

### Check Quality
```bash
flake8 scripts/ agents/ src/
mypy scripts/ agents/ src/
pytest tests/
```

### All Checks
```bash
make quality
```

---

**Follow these standards for maintainable, production-ready code!**

