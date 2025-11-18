# Contributing to py-thesaurus

Thank you for your interest in contributing to py-thesaurus! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and constructive in all interactions.

## How to Contribute

### Reporting Bugs

When reporting bugs, please include:

1. **Description**: Clear description of the issue
2. **Steps to Reproduce**: Minimal code example that demonstrates the bug
3. **Expected Behavior**: What you expected to happen
4. **Actual Behavior**: What actually happened
5. **Environment**: Python version, OS, etc.

Example:

```markdown
**Bug**: Fuzzy search returns incorrect results

**Steps to Reproduce**:
\`\`\`python
t = Thesaurus()
t.add_word("happy")
results = t.fuzzy_search("hapy")
\`\`\`

**Expected**: Should return "happy" with high similarity score
**Actual**: Returns empty list
**Environment**: Python 3.11, Linux
```

### Suggesting Enhancements

Enhancement suggestions are welcome! Please include:

1. **Use Case**: Why is this enhancement needed?
2. **Proposed Solution**: How should it work?
3. **Alternatives**: Other approaches considered
4. **Examples**: Code examples showing the proposed API

### Pull Requests

1. **Fork the Repository**
   ```bash
   git clone https://github.com/yourusername/py-thesaurus.git
   cd py-thesaurus
   ```

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Your Changes**
   - Write clean, readable code
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed

4. **Run Tests**
   ```bash
   pytest test_thesaurus.py -v
   ```

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add feature: brief description"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request**
   - Provide a clear title and description
   - Reference any related issues
   - Include test results

## Development Setup

### Prerequisites

- Python 3.7 or higher
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/py-thesaurus.git
cd py-thesaurus

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests to verify setup
pytest test_thesaurus.py -v
```

### Running Tests

```bash
# Run all tests
pytest test_thesaurus.py -v

# Run specific test class
pytest test_thesaurus.py::TestSynonyms -v

# Run with coverage
pytest test_thesaurus.py --cov=thesaurus --cov-report=html

# Run benchmarks
python3 benchmark.py
```

## Coding Standards

### Python Style

- Follow **PEP 8** style guidelines
- Use **type hints** for all function parameters and return values
- Write **docstrings** for all public methods (Google style)

Example:

```python
def add_synonym(self, word: str, synonym: str) -> None:
    """
    Add a bidirectional synonym relationship.

    Args:
        word: The first word
        synonym: The synonym to add

    Raises:
        InvalidWordError: If either word is invalid
    """
    # Implementation here
```

### Code Quality Tools

```bash
# Format code with black
black thesaurus.py cli.py test_thesaurus.py

# Check type hints with mypy
mypy thesaurus.py cli.py

# Lint with flake8
flake8 thesaurus.py cli.py test_thesaurus.py

# Sort imports with isort
isort thesaurus.py cli.py test_thesaurus.py
```

## Testing Guidelines

### Writing Tests

- Use pytest for all tests
- Aim for high code coverage (>90%)
- Test both success and error cases
- Use descriptive test names

Example:

```python
def test_add_synonym_creates_bidirectional_relationship():
    """Test that add_synonym creates relationships in both directions."""
    t = Thesaurus()
    t.add_synonym("happy", "joyful")

    assert "joyful" in t.get_synonyms("happy")
    assert "happy" in t.get_synonyms("joyful")
```

### Test Categories

Tests are organized into classes by functionality:

- `TestThesaurusBasics`: Basic initialization and operations
- `TestSynonyms`: Synonym-related functionality
- `TestAntonyms`: Antonym-related functionality
- `TestCategories`: Category management
- `TestFuzzySearch`: Fuzzy matching
- `TestPersistence`: Save/load operations
- `TestExport`: Export functionality
- `TestIntegration`: End-to-end workflows

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def method_name(param1: str, param2: int) -> bool:
    """
    Brief description of what the method does.

    Longer description with more details if needed.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ExceptionType: When this exception is raised

    Examples:
        >>> method_name("test", 42)
        True
    """
    pass
```

### Updating README

When adding new features:

1. Add to the features list
2. Update API reference
3. Add usage examples
4. Update CLI documentation if applicable

## Performance Considerations

- Use appropriate data structures (sets for uniqueness, dicts for fast lookup)
- Avoid unnecessary iterations
- Consider memory usage for large datasets
- Profile performance-critical code

Run benchmarks to verify performance:

```bash
python3 benchmark.py
```

## Versioning

We use **Semantic Versioning** (SemVer):

- **MAJOR**: Incompatible API changes
- **MINOR**: Backwards-compatible functionality additions
- **PATCH**: Backwards-compatible bug fixes

## Release Process

1. Update version in `setup.py` and metadata
2. Update CHANGELOG.md
3. Run all tests
4. Create git tag
5. Push to repository

## Project Structure

```
py-thesaurus/
├── thesaurus.py          # Main library
├── cli.py                # Command-line interface
├── test_thesaurus.py     # Test suite
├── benchmark.py          # Performance benchmarks
├── setup.py              # Package setup
├── requirements.txt      # Core dependencies
├── requirements-dev.txt  # Development dependencies
├── README.md             # User documentation
├── CONTRIBUTING.md       # This file
└── examples/             # Example scripts and data
    ├── basic_usage.py
    ├── emotions_thesaurus.json
    └── programming_thesaurus.json
```

## Key Modules and Classes

### `thesaurus.py`

- **Thesaurus**: Main class for thesaurus operations
- **ThesaurusError**: Base exception class
- **WordNotFoundError**: Raised when word doesn't exist
- **InvalidWordError**: Raised for invalid words

### `cli.py`

- **ThesaurusCLI**: Command-line interface handler
- **main()**: Entry point for CLI

## Common Tasks

### Adding a New Feature

1. Design the API
2. Write tests first (TDD)
3. Implement the feature
4. Update documentation
5. Run all tests
6. Create pull request

### Fixing a Bug

1. Write a test that reproduces the bug
2. Fix the bug
3. Verify the test passes
4. Check for similar issues
5. Update documentation if needed

### Improving Performance

1. Profile the code to identify bottlenecks
2. Optimize the slow parts
3. Run benchmarks before and after
4. Ensure tests still pass
5. Document performance improvements

## Getting Help

- **Issues**: Browse existing issues or create a new one
- **Discussions**: Start a discussion for questions or ideas
- **Email**: Contact maintainers (if applicable)

## Recognition

Contributors will be recognized in:

- CONTRIBUTORS.md file
- Release notes
- Project documentation

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

## Questions?

If you have questions about contributing, please:

1. Check existing issues and documentation
2. Create a new issue with the "question" label
3. Contact the maintainers

---

**Thank you for contributing to py-thesaurus!**
