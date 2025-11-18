.PHONY: help install install-dev test test-cov test-verbose clean format lint benchmark run-examples

# Default target
help:
	@echo "py-thesaurus - Makefile Commands"
	@echo "================================="
	@echo ""
	@echo "Setup:"
	@echo "  make install        Install package"
	@echo "  make install-dev    Install with development dependencies"
	@echo ""
	@echo "Testing:"
	@echo "  make test           Run tests"
	@echo "  make test-verbose   Run tests with verbose output"
	@echo "  make test-cov       Run tests with coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make format         Format code with black"
	@echo "  make lint           Run linters (flake8, mypy)"
	@echo "  make check          Run format + lint"
	@echo ""
	@echo "Performance:"
	@echo "  make benchmark      Run performance benchmarks"
	@echo ""
	@echo "Examples:"
	@echo "  make run-examples   Run example scripts"
	@echo "  make demo           Run main demo"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean          Remove generated files"
	@echo "  make clean-all      Remove all generated files including caches"

# Installation
install:
	pip install -e .

install-dev:
	pip install -e .
	pip install -r requirements-dev.txt

# Testing
test:
	pytest test_thesaurus.py

test-verbose:
	pytest test_thesaurus.py -v

test-cov:
	pytest test_thesaurus.py --cov=thesaurus --cov-report=html --cov-report=term
	@echo ""
	@echo "Coverage report generated in htmlcov/index.html"

# Code quality
format:
	black thesaurus.py cli.py test_thesaurus.py benchmark.py
	isort thesaurus.py cli.py test_thesaurus.py benchmark.py

lint:
	flake8 thesaurus.py cli.py test_thesaurus.py --max-line-length=100
	mypy thesaurus.py cli.py

check: format lint
	@echo "✓ Code formatting and linting complete"

# Performance
benchmark:
	python3 benchmark.py

# Examples
run-examples:
	python3 examples/basic_usage.py

demo:
	python3 thesaurus.py

# Cleanup
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	rm -rf __pycache__/
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*~" -delete

clean-all: clean
	rm -rf .mypy_cache/
	rm -rf .tox/
	rm -f /tmp/thesaurus*.json
	rm -f /tmp/thesaurus*.csv
	rm -f /tmp/thesaurus*.txt

# Build and distribution
build:
	python3 setup.py sdist bdist_wheel

upload-test:
	python3 -m twine upload --repository testpypi dist/*

upload:
	python3 -m twine upload dist/*

# Development utilities
watch-test:
	while true; do \
		clear; \
		make test; \
		sleep 2; \
	done

init-dev: install-dev
	@echo "✓ Development environment initialized"
	@echo "Run 'make test' to verify installation"
