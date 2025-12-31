.PHONY: help install test lint format type-check quality clean

help:
	@echo "Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make type-check   - Run type checking"
	@echo "  make quality      - Run all quality checks"
	@echo "  make clean        - Clean temporary files"

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v --cov=scripts --cov=agents --cov-report=html --cov-report=term

lint:
	flake8 scripts/ agents/ src/ --max-line-length=100 --extend-ignore=E203
	pylint scripts/ agents/ src/ --max-line-length=100

format:
	black scripts/ agents/ src/ tests/ --line-length=100
	isort scripts/ agents/ src/ tests/ --profile=black --line-length=100

type-check:
	mypy scripts/ agents/ src/ --ignore-missing-imports

quality: format lint type-check test
	@echo "All quality checks passed!"

clean:
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} +
	find . -type d -name ".pytest_cache" -exec rm -r {} +
	find . -type d -name ".mypy_cache" -exec rm -r {} +
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf dist/
	rm -rf build/



