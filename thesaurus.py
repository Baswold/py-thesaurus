"""
Advanced Thesaurus Library
A comprehensive thesaurus implementation with persistence, fuzzy matching,
antonyms support, categorization, and advanced search capabilities.
"""

import json
import csv
from typing import Dict, Set, List, Optional, Tuple, Any
from pathlib import Path
from difflib import SequenceMatcher
from collections import defaultdict, Counter
from datetime import datetime
import re


class ThesaurusError(Exception):
    """Base exception for thesaurus operations."""
    pass


class WordNotFoundError(ThesaurusError):
    """Raised when a word is not found in the thesaurus."""
    pass


class InvalidWordError(ThesaurusError):
    """Raised when an invalid word is provided."""
    pass


class Thesaurus:
    """
    A comprehensive thesaurus implementation with advanced features.

    Features:
    - Synonym and antonym management
    - Persistence (JSON save/load)
    - Fuzzy matching for typo-tolerant searches
    - Word categorization and tagging
    - Usage statistics tracking
    - Batch operations
    - Export to multiple formats (JSON, CSV, TXT)
    - Advanced search with partial matching

    Attributes:
        words (Dict[str, Set[str]]): Mapping of words to their synonyms
        antonyms (Dict[str, Set[str]]): Mapping of words to their antonyms
        categories (Dict[str, Set[str]]): Mapping of categories to words
        word_categories (Dict[str, Set[str]]): Mapping of words to categories
        stats (Counter): Usage statistics for word lookups
        metadata (Dict[str, Any]): Additional metadata
    """

    def __init__(self):
        """Initialize an empty thesaurus with all data structures."""
        self.words: Dict[str, Set[str]] = {}
        self.antonyms: Dict[str, Set[str]] = {}
        self.categories: Dict[str, Set[str]] = defaultdict(set)
        self.word_categories: Dict[str, Set[str]] = defaultdict(set)
        self.stats: Counter = Counter()
        self.metadata: Dict[str, Any] = {
            'created_at': datetime.now().isoformat(),
            'modified_at': datetime.now().isoformat(),
            'version': '2.0.0'
        }

    def _validate_word(self, word: str) -> str:
        """
        Validate and normalize a word.

        Args:
            word: The word to validate

        Returns:
            The normalized (lowercase) word

        Raises:
            InvalidWordError: If the word is invalid
        """
        if not word or not isinstance(word, str):
            raise InvalidWordError(f"Invalid word: {word}")

        word = word.strip().lower()

        if not word:
            raise InvalidWordError("Word cannot be empty or whitespace")

        # Allow letters, numbers, hyphens, apostrophes, underscores, and spaces (for phrases)
        if not re.match(r"^[a-z0-9\s\-'_]+$", word):
            raise InvalidWordError(
                f"Word contains invalid characters: {word}"
            )

        return word

    def _update_metadata(self) -> None:
        """Update the metadata timestamp."""
        self.metadata['modified_at'] = datetime.now().isoformat()

    def add_word(
        self,
        word: str,
        synonyms: Optional[List[str]] = None,
        antonyms: Optional[List[str]] = None,
        categories: Optional[List[str]] = None
    ) -> None:
        """
        Add a word to the thesaurus with optional synonyms, antonyms, and categories.

        Args:
            word: The word to add
            synonyms: Optional list of synonyms
            antonyms: Optional list of antonyms
            categories: Optional list of categories to assign

        Raises:
            InvalidWordError: If the word or any synonym/antonym is invalid
        """
        word = self._validate_word(word)

        if word not in self.words:
            self.words[word] = set()

        if word not in self.antonyms:
            self.antonyms[word] = set()

        # Add synonyms
        if synonyms:
            for synonym in synonyms:
                self.add_synonym(word, synonym)

        # Add antonyms
        if antonyms:
            for antonym in antonyms:
                self.add_antonym(word, antonym)

        # Add categories
        if categories:
            for category in categories:
                self.add_to_category(word, category)

        self._update_metadata()

    def add_synonym(self, word: str, synonym: str) -> None:
        """
        Add a bidirectional synonym relationship.

        Args:
            word: The first word
            synonym: The synonym to add

        Raises:
            InvalidWordError: If either word is invalid
        """
        word = self._validate_word(word)
        synonym = self._validate_word(synonym)

        if word == synonym:
            return  # Don't add self-references

        if word not in self.words:
            self.words[word] = set()
        if synonym not in self.words:
            self.words[synonym] = set()

        self.words[word].add(synonym)
        self.words[synonym].add(word)

        self._update_metadata()

    def add_antonym(self, word: str, antonym: str) -> None:
        """
        Add a bidirectional antonym relationship.

        Args:
            word: The first word
            antonym: The antonym to add

        Raises:
            InvalidWordError: If either word is invalid
        """
        word = self._validate_word(word)
        antonym = self._validate_word(antonym)

        if word == antonym:
            return  # Don't add self-references

        if word not in self.antonyms:
            self.antonyms[word] = set()
        if antonym not in self.antonyms:
            self.antonyms[antonym] = set()

        # Ensure both words exist in the main dictionary
        if word not in self.words:
            self.words[word] = set()
        if antonym not in self.words:
            self.words[antonym] = set()

        self.antonyms[word].add(antonym)
        self.antonyms[antonym].add(word)

        self._update_metadata()

    def add_to_category(self, word: str, category: str) -> None:
        """
        Add a word to a category.

        Args:
            word: The word to categorize
            category: The category name

        Raises:
            InvalidWordError: If the word is invalid
        """
        word = self._validate_word(word)
        category = category.strip().lower()

        if not category:
            raise InvalidWordError("Category cannot be empty")

        self.categories[category].add(word)
        self.word_categories[word].add(category)

        # Ensure word exists
        if word not in self.words:
            self.words[word] = set()

        self._update_metadata()

    def remove_word(self, word: str) -> None:
        """
        Remove a word and all its relationships from the thesaurus.

        Args:
            word: The word to remove

        Raises:
            InvalidWordError: If the word is invalid
            WordNotFoundError: If the word doesn't exist
        """
        word = self._validate_word(word)

        if word not in self.words:
            raise WordNotFoundError(f"Word not found: {word}")

        # Remove from synonyms
        synonyms = self.words[word].copy()
        for synonym in synonyms:
            if synonym in self.words:
                self.words[synonym].discard(word)
        del self.words[word]

        # Remove from antonyms
        if word in self.antonyms:
            antonyms = self.antonyms[word].copy()
            for antonym in antonyms:
                if antonym in self.antonyms:
                    self.antonyms[antonym].discard(word)
            del self.antonyms[word]

        # Remove from categories
        if word in self.word_categories:
            for category in self.word_categories[word]:
                if category in self.categories:
                    self.categories[category].discard(word)
            del self.word_categories[word]

        # Remove from stats
        if word in self.stats:
            del self.stats[word]

        self._update_metadata()

    def get_synonyms(self, word: str, track_stats: bool = True) -> List[str]:
        """
        Get all synonyms for a word.

        Args:
            word: The word to look up
            track_stats: Whether to track this lookup in statistics

        Returns:
            List of synonyms (empty if word not found)

        Raises:
            InvalidWordError: If the word is invalid
        """
        word = self._validate_word(word)

        if track_stats:
            self.stats[word] += 1

        return sorted(list(self.words.get(word, set())))

    def get_antonyms(self, word: str, track_stats: bool = True) -> List[str]:
        """
        Get all antonyms for a word.

        Args:
            word: The word to look up
            track_stats: Whether to track this lookup in statistics

        Returns:
            List of antonyms (empty if word not found)

        Raises:
            InvalidWordError: If the word is invalid
        """
        word = self._validate_word(word)

        if track_stats:
            self.stats[word] += 1

        return sorted(list(self.antonyms.get(word, set())))

    def find_synonyms(self, word: str) -> List[str]:
        """
        Alias for get_synonyms for backward compatibility.

        Args:
            word: The word to look up

        Returns:
            List of synonyms
        """
        return self.get_synonyms(word)

    def get_categories(self, word: str) -> List[str]:
        """
        Get all categories a word belongs to.

        Args:
            word: The word to look up

        Returns:
            List of category names

        Raises:
            InvalidWordError: If the word is invalid
        """
        word = self._validate_word(word)
        return sorted(list(self.word_categories.get(word, set())))

    def get_words_in_category(self, category: str) -> List[str]:
        """
        Get all words in a category.

        Args:
            category: The category name

        Returns:
            List of words in the category
        """
        category = category.strip().lower()
        return sorted(list(self.categories.get(category, set())))

    def fuzzy_search(
        self,
        query: str,
        threshold: float = 0.6,
        limit: int = 10
    ) -> List[Tuple[str, float]]:
        """
        Perform fuzzy matching to find similar words.

        Args:
            query: The search query
            threshold: Minimum similarity score (0.0 to 1.0)
            limit: Maximum number of results

        Returns:
            List of (word, similarity_score) tuples, sorted by score

        Raises:
            InvalidWordError: If the query is invalid
        """
        query = self._validate_word(query)

        matches = []
        for word in self.words.keys():
            similarity = SequenceMatcher(None, query, word).ratio()
            if similarity >= threshold:
                matches.append((word, similarity))

        # Sort by similarity (descending) and limit results
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[:limit]

    def partial_search(self, pattern: str) -> List[str]:
        """
        Search for words containing a pattern.

        Args:
            pattern: The pattern to search for

        Returns:
            List of matching words
        """
        pattern = pattern.strip().lower()
        if not pattern:
            return []

        matches = [word for word in self.words.keys() if pattern in word]
        return sorted(matches)

    def regex_search(self, pattern: str) -> List[str]:
        """
        Search for words matching a regex pattern.

        Args:
            pattern: Regular expression pattern

        Returns:
            List of matching words

        Raises:
            re.error: If the pattern is invalid
        """
        compiled = re.compile(pattern, re.IGNORECASE)
        matches = [word for word in self.words.keys() if compiled.search(word)]
        return sorted(matches)

    def get_word_info(self, word: str) -> Dict[str, Any]:
        """
        Get comprehensive information about a word.

        Args:
            word: The word to look up

        Returns:
            Dictionary containing all information about the word

        Raises:
            InvalidWordError: If the word is invalid
            WordNotFoundError: If the word doesn't exist
        """
        word = self._validate_word(word)

        if word not in self.words:
            raise WordNotFoundError(f"Word not found: {word}")

        return {
            'word': word,
            'synonyms': self.get_synonyms(word, track_stats=False),
            'antonyms': self.get_antonyms(word, track_stats=False),
            'categories': self.get_categories(word),
            'lookup_count': self.stats.get(word, 0)
        }

    def batch_add_words(
        self,
        words_data: List[Dict[str, Any]]
    ) -> Dict[str, List[str]]:
        """
        Add multiple words at once.

        Args:
            words_data: List of dictionaries with word data
                Each dict should have: 'word', 'synonyms', 'antonyms', 'categories'

        Returns:
            Dictionary with 'success' and 'failed' lists
        """
        results = {'success': [], 'failed': []}

        for word_data in words_data:
            try:
                word = word_data.get('word')
                if not word:
                    results['failed'].append('(empty word)')
                    continue

                self.add_word(
                    word=word,
                    synonyms=word_data.get('synonyms'),
                    antonyms=word_data.get('antonyms'),
                    categories=word_data.get('categories')
                )
                results['success'].append(word)
            except Exception as e:
                results['failed'].append(f"{word_data.get('word', 'unknown')}: {str(e)}")

        return results

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get usage statistics.

        Returns:
            Dictionary with various statistics
        """
        return {
            'total_words': len(self.words),
            'total_synonyms': sum(len(syns) for syns in self.words.values()),
            'total_antonyms': sum(len(ants) for ants in self.antonyms.values()),
            'total_categories': len(self.categories),
            'total_lookups': sum(self.stats.values()),
            'most_looked_up': self.stats.most_common(10),
            'metadata': self.metadata
        }

    def clear_statistics(self) -> None:
        """Clear all usage statistics."""
        self.stats.clear()

    def save(self, filepath: str) -> None:
        """
        Save the thesaurus to a JSON file.

        Args:
            filepath: Path to save the file

        Raises:
            IOError: If the file cannot be written
        """
        data = {
            'words': {k: list(v) for k, v in self.words.items()},
            'antonyms': {k: list(v) for k, v in self.antonyms.items()},
            'categories': {k: list(v) for k, v in self.categories.items()},
            'word_categories': {k: list(v) for k, v in self.word_categories.items()},
            'stats': dict(self.stats),
            'metadata': self.metadata
        }

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load(self, filepath: str) -> None:
        """
        Load the thesaurus from a JSON file.

        Args:
            filepath: Path to load from

        Raises:
            IOError: If the file cannot be read
            json.JSONDecodeError: If the file is not valid JSON
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.words = {k: set(v) for k, v in data.get('words', {}).items()}
        self.antonyms = {k: set(v) for k, v in data.get('antonyms', {}).items()}

        self.categories = defaultdict(set)
        for k, v in data.get('categories', {}).items():
            self.categories[k] = set(v)

        self.word_categories = defaultdict(set)
        for k, v in data.get('word_categories', {}).items():
            self.word_categories[k] = set(v)

        self.stats = Counter(data.get('stats', {}))
        self.metadata = data.get('metadata', {
            'created_at': datetime.now().isoformat(),
            'modified_at': datetime.now().isoformat(),
            'version': '2.0.0'
        })

    def export_json(self, filepath: str, pretty: bool = True) -> None:
        """
        Export thesaurus data to JSON.

        Args:
            filepath: Path to save the file
            pretty: Whether to format with indentation
        """
        data = {
            word: {
                'synonyms': self.get_synonyms(word, track_stats=False),
                'antonyms': self.get_antonyms(word, track_stats=False),
                'categories': self.get_categories(word)
            }
            for word in self.words.keys()
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(data, f, ensure_ascii=False)

    def export_csv(self, filepath: str) -> None:
        """
        Export thesaurus data to CSV.

        Args:
            filepath: Path to save the file
        """
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Word', 'Synonyms', 'Antonyms', 'Categories'])

            for word in sorted(self.words.keys()):
                synonyms = ', '.join(self.get_synonyms(word, track_stats=False))
                antonyms = ', '.join(self.get_antonyms(word, track_stats=False))
                categories = ', '.join(self.get_categories(word))
                writer.writerow([word, synonyms, antonyms, categories])

    def export_txt(self, filepath: str) -> None:
        """
        Export thesaurus data to a human-readable text file.

        Args:
            filepath: Path to save the file
        """
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("THESAURUS DATA\n")
            f.write("=" * 70 + "\n\n")

            stats = self.get_statistics()
            f.write(f"Total Words: {stats['total_words']}\n")
            f.write(f"Total Synonyms: {stats['total_synonyms']}\n")
            f.write(f"Total Antonyms: {stats['total_antonyms']}\n")
            f.write(f"Total Categories: {stats['total_categories']}\n\n")

            f.write("=" * 70 + "\n")
            f.write("WORDS\n")
            f.write("=" * 70 + "\n\n")

            for word in sorted(self.words.keys()):
                f.write(f"Word: {word}\n")

                synonyms = self.get_synonyms(word, track_stats=False)
                if synonyms:
                    f.write(f"  Synonyms: {', '.join(synonyms)}\n")

                antonyms = self.get_antonyms(word, track_stats=False)
                if antonyms:
                    f.write(f"  Antonyms: {', '.join(antonyms)}\n")

                categories = self.get_categories(word)
                if categories:
                    f.write(f"  Categories: {', '.join(categories)}\n")

                f.write("\n")

    def __str__(self) -> str:
        """String representation of the thesaurus."""
        return (f"Thesaurus(words={len(self.words)}, "
                f"categories={len(self.categories)}, "
                f"version={self.metadata.get('version', 'unknown')})")

    def __repr__(self) -> str:
        """Detailed representation of the thesaurus."""
        return self.__str__()

    def __len__(self) -> int:
        """Return the number of words in the thesaurus."""
        return len(self.words)

    def __contains__(self, word: str) -> bool:
        """Check if a word exists in the thesaurus."""
        try:
            word = self._validate_word(word)
            return word in self.words
        except InvalidWordError:
            return False


def main():
    """Main demo function showcasing thesaurus features."""
    print("=" * 70)
    print("ADVANCED PYTHON THESAURUS - COMPREHENSIVE DEMO")
    print("=" * 70)
    print()

    # Initialize thesaurus
    thesaurus = Thesaurus()

    # Add words with various relationships
    print("1. Adding words with synonyms, antonyms, and categories...")
    thesaurus.add_word(
        "happy",
        synonyms=["joyful", "cheerful", "glad", "pleased", "delighted"],
        antonyms=["sad", "unhappy", "miserable"],
        categories=["emotions", "positive"]
    )

    thesaurus.add_word(
        "sad",
        synonyms=["unhappy", "sorrowful", "dejected", "melancholy", "gloomy"],
        antonyms=["happy", "joyful", "cheerful"],
        categories=["emotions", "negative"]
    )

    thesaurus.add_word(
        "big",
        synonyms=["large", "huge", "enormous", "massive", "gigantic"],
        antonyms=["small", "tiny", "little"],
        categories=["size", "adjectives"]
    )

    thesaurus.add_word(
        "small",
        synonyms=["tiny", "little", "miniature", "petite", "minuscule"],
        antonyms=["big", "large", "huge"],
        categories=["size", "adjectives"]
    )

    thesaurus.add_word(
        "fast",
        synonyms=["quick", "rapid", "swift", "speedy"],
        antonyms=["slow", "sluggish"],
        categories=["speed", "adjectives"]
    )

    thesaurus.add_word(
        "slow",
        synonyms=["sluggish", "unhurried", "leisurely"],
        antonyms=["fast", "quick", "rapid"],
        categories=["speed", "adjectives"]
    )

    print("✓ Added 6 words with full relationships\n")

    # Basic lookups
    print("2. Basic synonym and antonym lookups...")
    print(f"   Synonyms for 'happy': {thesaurus.get_synonyms('happy')}")
    print(f"   Antonyms for 'happy': {thesaurus.get_antonyms('happy')}")
    print(f"   Synonyms for 'big': {thesaurus.get_synonyms('big')}")
    print(f"   Antonyms for 'big': {thesaurus.get_antonyms('big')}")
    print()

    # Category queries
    print("3. Category-based queries...")
    print(f"   Words in 'emotions' category: {thesaurus.get_words_in_category('emotions')}")
    print(f"   Words in 'size' category: {thesaurus.get_words_in_category('size')}")
    print(f"   Categories for 'happy': {thesaurus.get_categories('happy')}")
    print()

    # Fuzzy search
    print("4. Fuzzy search (typo tolerance)...")
    print(f"   Searching for 'hapy' (typo): {thesaurus.fuzzy_search('hapy', threshold=0.7)}")
    print(f"   Searching for 'smal' (typo): {thesaurus.fuzzy_search('smal', threshold=0.7)}")
    print()

    # Partial search
    print("5. Partial/pattern search...")
    print(f"   Words containing 'app': {thesaurus.partial_search('app')}")
    print(f"   Words containing 'ge': {thesaurus.partial_search('ge')}")
    print()

    # Comprehensive word info
    print("6. Comprehensive word information...")
    info = thesaurus.get_word_info('happy')
    print(f"   Info for 'happy':")
    print(f"     - Synonyms: {info['synonyms']}")
    print(f"     - Antonyms: {info['antonyms']}")
    print(f"     - Categories: {info['categories']}")
    print(f"     - Lookup count: {info['lookup_count']}")
    print()

    # Statistics
    print("7. Usage statistics...")
    stats = thesaurus.get_statistics()
    print(f"   Total words: {stats['total_words']}")
    print(f"   Total synonyms: {stats['total_synonyms']}")
    print(f"   Total antonyms: {stats['total_antonyms']}")
    print(f"   Total categories: {stats['total_categories']}")
    print(f"   Total lookups: {stats['total_lookups']}")
    print(f"   Most looked up: {stats['most_looked_up']}")
    print()

    # Batch operations
    print("8. Batch add operations...")
    batch_data = [
        {
            'word': 'beautiful',
            'synonyms': ['pretty', 'lovely', 'gorgeous', 'stunning'],
            'antonyms': ['ugly', 'hideous'],
            'categories': ['appearance', 'positive']
        },
        {
            'word': 'ugly',
            'synonyms': ['hideous', 'unattractive', 'unsightly'],
            'antonyms': ['beautiful', 'pretty', 'lovely'],
            'categories': ['appearance', 'negative']
        }
    ]
    results = thesaurus.batch_add_words(batch_data)
    print(f"   Successfully added: {results['success']}")
    print(f"   Failed: {results['failed']}")
    print()

    # Persistence
    print("9. Saving and loading...")
    save_path = "/tmp/thesaurus_demo.json"
    thesaurus.save(save_path)
    print(f"   ✓ Saved to {save_path}")

    # Create new instance and load
    new_thesaurus = Thesaurus()
    new_thesaurus.load(save_path)
    print(f"   ✓ Loaded into new instance")
    print(f"   ✓ Verification: {len(new_thesaurus)} words loaded")
    print()

    # Export to different formats
    print("10. Exporting to various formats...")
    thesaurus.export_json("/tmp/thesaurus_export.json")
    print("    ✓ Exported to JSON")

    thesaurus.export_csv("/tmp/thesaurus_export.csv")
    print("    ✓ Exported to CSV")

    thesaurus.export_txt("/tmp/thesaurus_export.txt")
    print("    ✓ Exported to TXT")
    print()

    # Advanced features
    print("11. Advanced operations...")

    # Add individual synonym
    thesaurus.add_synonym("happy", "ecstatic")
    print(f"    Added 'ecstatic' as synonym for 'happy'")
    print(f"    Updated synonyms: {thesaurus.get_synonyms('happy')}")
    print()

    # Regex search
    print("12. Regex search...")
    print(f"    Words starting with 's': {thesaurus.regex_search('^s')}")
    print(f"    Words ending with 'y': {thesaurus.regex_search('y$')}")
    print()

    # Final statistics
    print("=" * 70)
    print("FINAL STATISTICS")
    print("=" * 70)
    final_stats = thesaurus.get_statistics()
    print(f"Total words in thesaurus: {final_stats['total_words']}")
    print(f"Total synonym relationships: {final_stats['total_synonyms']}")
    print(f"Total antonym relationships: {final_stats['total_antonyms']}")
    print(f"Total categories: {final_stats['total_categories']}")
    print(f"Total lookups performed: {final_stats['total_lookups']}")
    print(f"Thesaurus version: {final_stats['metadata']['version']}")
    print()
    print("Demo completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
