# Advanced Python Thesaurus

A comprehensive, feature-rich thesaurus library with persistence, fuzzy matching, antonyms support, categorization, and a powerful command-line interface.

## Features

- **Synonym & Antonym Management**: Bidirectional relationships between words
- **Persistent Storage**: Save and load your thesaurus in JSON format
- **Fuzzy Matching**: Typo-tolerant search using similarity algorithms
- **Word Categorization**: Organize words into custom categories
- **Usage Statistics**: Track which words are looked up most frequently
- **Batch Operations**: Add multiple words at once efficiently
- **Multiple Export Formats**: Export to JSON, CSV, or human-readable text
- **Advanced Search**:
  - Partial/substring matching
  - Regular expression support
  - Fuzzy similarity search
- **Type Hints & Documentation**: Fully type-hinted with comprehensive docstrings
- **Comprehensive Testing**: Extensive test suite with pytest
- **CLI Interface**: Full-featured command-line tool

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd py-thesaurus

# No external dependencies required (uses Python standard library)
# For testing, install pytest:
pip install pytest
```

## Quick Start

### As a Library

```python
from thesaurus import Thesaurus

# Create a new thesaurus
t = Thesaurus()

# Add words with synonyms, antonyms, and categories
t.add_word(
    "happy",
    synonyms=["joyful", "cheerful", "glad"],
    antonyms=["sad", "unhappy"],
    categories=["emotions", "positive"]
)

# Look up synonyms
synonyms = t.get_synonyms("happy")
print(synonyms)  # ['cheerful', 'glad', 'joyful']

# Look up antonyms
antonyms = t.get_antonyms("happy")
print(antonyms)  # ['sad', 'unhappy']

# Fuzzy search (handles typos)
results = t.fuzzy_search("hapy", threshold=0.7)
print(results)  # [('happy', 0.89), ...]

# Save for later use
t.save("my_thesaurus.json")

# Load existing thesaurus
new_t = Thesaurus()
new_t.load("my_thesaurus.json")
```

### Using the CLI

```bash
# Make the CLI executable
chmod +x cli.py

# Add a word with synonyms and antonyms
./cli.py add happy --synonyms joyful cheerful --antonyms sad unhappy

# Look up synonyms
./cli.py synonyms happy

# Search with fuzzy matching (handles typos)
./cli.py search --fuzzy hapy

# Get comprehensive word information
./cli.py info happy

# View statistics
./cli.py stats

# Export to different formats
./cli.py export output.json --format json
./cli.py export output.csv --format csv
./cli.py export output.txt --format txt

# List all words
./cli.py list --detailed --limit 100
```

## API Reference

### Thesaurus Class

#### Initialization

```python
thesaurus = Thesaurus()
```

Creates an empty thesaurus with all data structures initialized.

#### Adding Words

```python
# Add a word with optional relationships
thesaurus.add_word(
    word="happy",
    synonyms=["joyful", "cheerful"],      # Optional
    antonyms=["sad", "unhappy"],          # Optional
    categories=["emotions", "positive"]    # Optional
)

# Add individual synonym relationship
thesaurus.add_synonym("happy", "delighted")

# Add individual antonym relationship
thesaurus.add_antonym("happy", "miserable")

# Add word to category
thesaurus.add_to_category("happy", "adjectives")
```

#### Querying Words

```python
# Get synonyms
synonyms = thesaurus.get_synonyms("happy")

# Get antonyms
antonyms = thesaurus.get_antonyms("happy")

# Get categories for a word
categories = thesaurus.get_categories("happy")

# Get words in a category
words = thesaurus.get_words_in_category("emotions")

# Get comprehensive word information
info = thesaurus.get_word_info("happy")
# Returns: {
#     'word': 'happy',
#     'synonyms': [...],
#     'antonyms': [...],
#     'categories': [...],
#     'lookup_count': 5
# }
```

#### Searching

```python
# Fuzzy search (typo-tolerant)
results = thesaurus.fuzzy_search(
    "hapy",              # Query (can be misspelled)
    threshold=0.6,       # Minimum similarity (0.0-1.0)
    limit=10            # Maximum results
)
# Returns: [('happy', 0.89), ('happening', 0.65), ...]

# Partial/substring search
results = thesaurus.partial_search("app")
# Returns: ['happy', 'apple', 'application', ...]

# Regular expression search
results = thesaurus.regex_search("^h.*y$")
# Returns: ['happy', 'heavy', 'holy', ...]
```

#### Batch Operations

```python
# Add multiple words at once
batch_data = [
    {
        'word': 'happy',
        'synonyms': ['joyful', 'cheerful'],
        'antonyms': ['sad'],
        'categories': ['emotions']
    },
    {
        'word': 'sad',
        'synonyms': ['unhappy'],
        'antonyms': ['happy'],
        'categories': ['emotions']
    }
]

results = thesaurus.batch_add_words(batch_data)
# Returns: {
#     'success': ['happy', 'sad'],
#     'failed': []
# }
```

#### Statistics

```python
# Get comprehensive statistics
stats = thesaurus.get_statistics()
# Returns: {
#     'total_words': 100,
#     'total_synonyms': 250,
#     'total_antonyms': 50,
#     'total_categories': 10,
#     'total_lookups': 500,
#     'most_looked_up': [('happy', 50), ('sad', 30), ...],
#     'metadata': {...}
# }

# Clear statistics
thesaurus.clear_statistics()
```

#### Persistence

```python
# Save to file
thesaurus.save("thesaurus.json")

# Load from file
thesaurus.load("thesaurus.json")
```

#### Export

```python
# Export to JSON
thesaurus.export_json("output.json", pretty=True)

# Export to CSV
thesaurus.export_csv("output.csv")

# Export to text
thesaurus.export_txt("output.txt")
```

#### Removing Words

```python
# Remove a word and all its relationships
thesaurus.remove_word("happy")
```

#### Special Methods

```python
# Check if word exists
if "happy" in thesaurus:
    print("Word exists!")

# Get number of words
count = len(thesaurus)

# String representation
print(thesaurus)  # Thesaurus(words=100, categories=10, version=2.0.0)
```

## CLI Commands

### add

Add a word to the thesaurus.

```bash
./cli.py add WORD [options]

Options:
  -s, --synonyms SYN1 SYN2 ...    Synonyms to add
  -a, --antonyms ANT1 ANT2 ...    Antonyms to add
  -c, --categories CAT1 CAT2 ...  Categories to assign
  --no-save                       Don't save after operation

Examples:
  ./cli.py add happy --synonyms joyful cheerful --antonyms sad
  ./cli.py add fast --categories speed adjectives
```

### remove

Remove a word from the thesaurus.

```bash
./cli.py remove WORD [--no-save]

Examples:
  ./cli.py remove happy
```

### synonyms

Get synonyms for a word.

```bash
./cli.py synonyms WORD [--no-save]

Examples:
  ./cli.py synonyms happy
```

### antonyms

Get antonyms for a word.

```bash
./cli.py antonyms WORD [--no-save]

Examples:
  ./cli.py antonyms happy
```

### info

Get comprehensive information about a word.

```bash
./cli.py info WORD

Examples:
  ./cli.py info happy
```

### search

Search for words using various methods.

```bash
./cli.py search QUERY [options]

Options:
  --fuzzy              Use fuzzy matching (typo-tolerant)
  --regex              Use regular expression matching
  --threshold FLOAT    Fuzzy match threshold (0.0-1.0, default: 0.6)
  --limit NUM          Maximum results (default: 20)

Examples:
  ./cli.py search --fuzzy hapy
  ./cli.py search --regex "^h.*y$"
  ./cli.py search app  # Partial search (default)
```

### category

Manage categories.

```bash
./cli.py category [options]

Options:
  --list                List all categories
  --words CATEGORY      Show words in a category
  --add WORD CATEGORY   Add word to category
  --no-save             Don't save after operation

Examples:
  ./cli.py category --list
  ./cli.py category --words emotions
  ./cli.py category --add happy emotions
```

### stats

Show thesaurus statistics.

```bash
./cli.py stats [-v|--verbose]

Examples:
  ./cli.py stats
  ./cli.py stats --verbose
```

### export

Export thesaurus to various formats.

```bash
./cli.py export OUTPUT [options]

Options:
  --format {json,csv,txt}  Export format (default: json)
  --compact                Compact JSON (no whitespace)

Examples:
  ./cli.py export output.json --format json
  ./cli.py export data.csv --format csv
  ./cli.py export readable.txt --format txt
```

### import

Import words from JSON file.

```bash
./cli.py import FILE [options]

Options:
  --batch      Use batch import format
  -v           Show import details
  --no-save    Don't save after import

Examples:
  ./cli.py import words.json
  ./cli.py import batch.json --batch
```

### clear

Clear thesaurus or statistics.

```bash
./cli.py clear [options]

Options:
  --stats-only  Clear only statistics, keep words
  --force       Skip confirmation
  --no-save     Don't save after clearing

Examples:
  ./cli.py clear --stats-only
  ./cli.py clear --force
```

### list

List all words in the thesaurus.

```bash
./cli.py list [options]

Options:
  --detailed     Show detailed information for each word
  --limit NUM    Maximum words to show (default: 50)

Examples:
  ./cli.py list
  ./cli.py list --detailed --limit 100
```

## Advanced Usage

### Custom Thesaurus File Location

By default, the CLI stores the thesaurus in `~/.thesaurus.json`. You can specify a custom location:

```bash
./cli.py -f /path/to/custom.json add happy --synonyms joyful
./cli.py -f /path/to/custom.json synonyms happy
```

### Fuzzy Search Tuning

The fuzzy search uses the Levenshtein distance algorithm. Adjust the threshold based on your needs:

- **0.9-1.0**: Nearly exact matches
- **0.7-0.9**: Small typos (1-2 characters)
- **0.5-0.7**: Moderate differences
- **0.3-0.5**: Loose matching

```python
# Very strict
results = thesaurus.fuzzy_search("happy", threshold=0.9)

# Very loose
results = thesaurus.fuzzy_search("hapy", threshold=0.4)
```

### Batch Import Format

For batch imports, use this JSON format:

```json
[
  {
    "word": "happy",
    "synonyms": ["joyful", "cheerful"],
    "antonyms": ["sad"],
    "categories": ["emotions", "positive"]
  },
  {
    "word": "sad",
    "synonyms": ["unhappy"],
    "antonyms": ["happy"],
    "categories": ["emotions", "negative"]
  }
]
```

### Category-Based Organization

Organize your thesaurus with categories:

```python
# Add words to categories
t.add_word("happy", categories=["emotions", "positive", "adjectives"])
t.add_word("sad", categories=["emotions", "negative", "adjectives"])

# Query by category
positive_words = t.get_words_in_category("positive")
emotions = t.get_words_in_category("emotions")

# Find all categories for a word
categories = t.get_categories("happy")
```

## Error Handling

The library raises specific exceptions for different error conditions:

```python
from thesaurus import (
    Thesaurus,
    ThesaurusError,       # Base exception
    WordNotFoundError,    # Word doesn't exist
    InvalidWordError      # Invalid word format
)

try:
    t = Thesaurus()
    t.add_word("hello123")  # Numbers not allowed
except InvalidWordError as e:
    print(f"Invalid word: {e}")

try:
    t.remove_word("nonexistent")
except WordNotFoundError as e:
    print(f"Word not found: {e}")
```

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest test_thesaurus.py -v

# Run specific test class
pytest test_thesaurus.py::TestSynonyms -v

# Run with coverage
pytest test_thesaurus.py --cov=thesaurus --cov-report=html
```

The test suite includes:
- Unit tests for all methods
- Integration tests for complex workflows
- Edge case testing
- Error condition validation
- Persistence testing
- Export/import validation

## Architecture

### Data Structures

- **words**: `Dict[str, Set[str]]` - Maps words to their synonyms
- **antonyms**: `Dict[str, Set[str]]` - Maps words to their antonyms
- **categories**: `Dict[str, Set[str]]` - Maps categories to words
- **word_categories**: `Dict[str, Set[str]]` - Maps words to categories
- **stats**: `Counter` - Tracks lookup counts for each word
- **metadata**: `Dict[str, Any]` - Version, timestamps, etc.

### Design Principles

1. **Bidirectional Relationships**: Adding a synonym creates the relationship in both directions
2. **Case Insensitivity**: All words are normalized to lowercase
3. **Input Validation**: All inputs are validated before processing
4. **Statistics Tracking**: Lookups are tracked automatically (unless disabled)
5. **Immutable Returns**: Methods return new lists/dicts, not internal references

## Performance Considerations

- **Fuzzy Search**: O(n) complexity, where n is the number of words. For large thesauri (>10,000 words), consider implementing indexing.
- **Partial Search**: O(n) complexity. Efficient for moderate-sized thesauri.
- **Regex Search**: O(n) complexity with regex compilation overhead.
- **Lookup Operations**: O(1) average case for direct lookups.
- **Save/Load**: O(n) complexity with JSON serialization overhead.

## Limitations

- Words can only contain letters, hyphens, apostrophes, and spaces
- Unicode/international characters are not currently supported
- No word definitions (only relationships)
- No part-of-speech tagging
- Maximum file size limited by available memory

## Future Enhancements

Potential features for future versions:

- [ ] Database backend (SQLite, PostgreSQL)
- [ ] API server (REST/GraphQL)
- [ ] Web interface
- [ ] Unicode/international character support
- [ ] Word definitions
- [ ] Part-of-speech tagging
- [ ] Word etymology
- [ ] Integration with online thesaurus APIs
- [ ] Machine learning-based synonym suggestions
- [ ] Advanced relationship types (hypernyms, hyponyms, etc.)
- [ ] Import from other thesaurus formats
- [ ] Collaborative/shared thesauri

## Contributing

Contributions are welcome! Please ensure:

1. All tests pass: `pytest test_thesaurus.py`
2. Code follows PEP 8 style guidelines
3. New features include tests
4. Documentation is updated

## License

This project is provided as-is for educational and personal use.

## Examples

### Building a Domain-Specific Thesaurus

```python
# Create a programming thesaurus
t = Thesaurus()

# Add programming terms
t.add_word("function",
    synonyms=["method", "procedure", "subroutine"],
    categories=["programming", "basics"])

t.add_word("variable",
    synonyms=["identifier", "name", "symbol"],
    categories=["programming", "basics"])

t.add_word("bug",
    synonyms=["defect", "error", "issue"],
    antonyms=["feature"],
    categories=["programming", "debugging"])

# Save for team use
t.save("programming_thesaurus.json")
```

### Analyzing Usage Patterns

```python
# After extensive use
stats = t.get_statistics()

print(f"Most looked up words:")
for word, count in stats['most_looked_up'][:10]:
    print(f"  {word}: {count} times")

# Identify popular categories
for category in t.categories:
    words = t.get_words_in_category(category)
    print(f"{category}: {len(words)} words")
```

### Migration/Export

```python
# Export your data in multiple formats for backup
t.export_json("backup.json", pretty=True)
t.export_csv("spreadsheet.csv")
t.export_txt("readable_format.txt")
```

## Support

For issues, questions, or contributions, please refer to the project repository.

## Version History

- **2.0.0** - Complete rewrite with advanced features
  - Added antonyms support
  - Added fuzzy search
  - Added categorization
  - Added CLI interface
  - Added comprehensive tests
  - Added export functionality
  - Added statistics tracking
  - Added batch operations

- **1.0.0** - Initial simple implementation
  - Basic synonym support
  - Simple storage

---

**Happy word hunting!**
