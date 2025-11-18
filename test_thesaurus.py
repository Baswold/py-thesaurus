"""
Comprehensive test suite for the Thesaurus library.
Tests all functionality including synonyms, antonyms, categories,
persistence, fuzzy matching, and advanced search.
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from thesaurus import (
    Thesaurus,
    ThesaurusError,
    WordNotFoundError,
    InvalidWordError
)


class TestThesaurusBasics:
    """Test basic thesaurus operations."""

    def test_initialization(self):
        """Test thesaurus initialization."""
        t = Thesaurus()
        assert len(t) == 0
        assert t.words == {}
        assert t.antonyms == {}
        assert 'version' in t.metadata
        assert t.metadata['version'] == '2.0.0'

    def test_string_representation(self):
        """Test string and repr methods."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"])
        # Adding synonyms creates entries for both words
        assert "words=2" in str(t)
        assert "Thesaurus" in repr(t)

    def test_len(self):
        """Test __len__ method."""
        t = Thesaurus()
        assert len(t) == 0
        t.add_word("happy")
        assert len(t) == 1
        t.add_word("sad")
        assert len(t) == 2

    def test_contains(self):
        """Test __contains__ method."""
        t = Thesaurus()
        t.add_word("happy")
        assert "happy" in t
        assert "HAPPY" in t  # Case insensitive
        assert "sad" not in t
        assert "" not in t
        assert 123 not in t  # Invalid type


class TestWordValidation:
    """Test word validation and normalization."""

    def test_valid_words(self):
        """Test that valid words are accepted."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("HAPPY")  # Should normalize
        t.add_word("multi-word")  # Hyphenated
        t.add_word("it's")  # Apostrophe
        t.add_word("hello world")  # Phrase with space
        assert "happy" in t
        assert "multi-word" in t
        assert "it's" in t
        assert "hello world" in t

    def test_invalid_words(self):
        """Test that invalid words raise errors."""
        t = Thesaurus()

        with pytest.raises(InvalidWordError):
            t.add_word("")  # Empty

        with pytest.raises(InvalidWordError):
            t.add_word("   ")  # Whitespace only

        with pytest.raises(InvalidWordError):
            t.add_word("hello@world")  # Special characters

        with pytest.raises(InvalidWordError):
            t.add_word("hello#world")  # Special characters

        with pytest.raises(InvalidWordError):
            t.add_word(None)  # None type

    def test_word_normalization(self):
        """Test that words are normalized to lowercase."""
        t = Thesaurus()
        t.add_word("HaPPy", synonyms=["JOYFUL"])
        assert "happy" in t
        assert "joyful" in t
        assert t.get_synonyms("HAPPY") == ["joyful"]


class TestSynonyms:
    """Test synonym-related functionality."""

    def test_add_word_with_synonyms(self):
        """Test adding a word with synonyms."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful", "cheerful", "glad"])

        assert "happy" in t
        assert "joyful" in t
        assert "cheerful" in t
        assert "glad" in t

        # Check bidirectional relationships
        assert "joyful" in t.get_synonyms("happy")
        assert "happy" in t.get_synonyms("joyful")

    def test_add_synonym(self):
        """Test adding individual synonym."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_synonym("happy", "joyful")

        assert "joyful" in t.get_synonyms("happy")
        assert "happy" in t.get_synonyms("joyful")

    def test_get_synonyms(self):
        """Test retrieving synonyms."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful", "cheerful"])

        synonyms = t.get_synonyms("happy")
        assert sorted(synonyms) == ["cheerful", "joyful"]

        # Test non-existent word
        assert t.get_synonyms("nonexistent") == []

    def test_find_synonyms_alias(self):
        """Test find_synonyms as alias for get_synonyms."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"])

        assert t.find_synonyms("happy") == t.get_synonyms("happy")

    def test_self_synonym_prevention(self):
        """Test that words don't become their own synonyms."""
        t = Thesaurus()
        t.add_synonym("happy", "happy")

        # Should not add self-reference
        assert "happy" not in t.get_synonyms("happy")

    def test_synonym_statistics(self):
        """Test that synonym lookups are tracked in statistics."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"])

        t.get_synonyms("happy")
        t.get_synonyms("happy")
        t.get_synonyms("happy")

        assert t.stats["happy"] == 3

        # Test with track_stats=False
        t.get_synonyms("happy", track_stats=False)
        assert t.stats["happy"] == 3  # Should not increment


class TestAntonyms:
    """Test antonym-related functionality."""

    def test_add_word_with_antonyms(self):
        """Test adding a word with antonyms."""
        t = Thesaurus()
        t.add_word("happy", antonyms=["sad", "unhappy"])

        assert "sad" in t.antonyms["happy"]
        assert "unhappy" in t.antonyms["happy"]

        # Check bidirectional relationships
        assert "happy" in t.antonyms["sad"]
        assert "happy" in t.antonyms["unhappy"]

    def test_add_antonym(self):
        """Test adding individual antonym."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_antonym("happy", "sad")

        assert "sad" in t.get_antonyms("happy")
        assert "happy" in t.get_antonyms("sad")

    def test_get_antonyms(self):
        """Test retrieving antonyms."""
        t = Thesaurus()
        t.add_word("happy", antonyms=["sad", "miserable"])

        antonyms = t.get_antonyms("happy")
        assert sorted(antonyms) == ["miserable", "sad"]

        # Test non-existent word
        assert t.get_antonyms("nonexistent") == []

    def test_self_antonym_prevention(self):
        """Test that words don't become their own antonyms."""
        t = Thesaurus()
        t.add_antonym("happy", "happy")

        # Should not add self-reference
        assert "happy" not in t.get_antonyms("happy")

    def test_antonym_statistics(self):
        """Test that antonym lookups are tracked in statistics."""
        t = Thesaurus()
        t.add_word("happy", antonyms=["sad"])

        t.get_antonyms("happy")
        t.get_antonyms("happy")

        assert t.stats["happy"] == 2


class TestCategories:
    """Test categorization functionality."""

    def test_add_word_with_categories(self):
        """Test adding a word with categories."""
        t = Thesaurus()
        t.add_word("happy", categories=["emotions", "positive"])

        assert "emotions" in t.get_categories("happy")
        assert "positive" in t.get_categories("happy")

    def test_add_to_category(self):
        """Test adding word to category individually."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_to_category("happy", "emotions")

        assert "emotions" in t.get_categories("happy")
        assert "happy" in t.get_words_in_category("emotions")

    def test_get_words_in_category(self):
        """Test retrieving all words in a category."""
        t = Thesaurus()
        t.add_word("happy", categories=["emotions"])
        t.add_word("sad", categories=["emotions"])
        t.add_word("big", categories=["size"])

        emotions = t.get_words_in_category("emotions")
        assert sorted(emotions) == ["happy", "sad"]

        size_words = t.get_words_in_category("size")
        assert size_words == ["big"]

        # Non-existent category
        assert t.get_words_in_category("nonexistent") == []

    def test_multiple_categories_per_word(self):
        """Test that words can belong to multiple categories."""
        t = Thesaurus()
        t.add_word("happy", categories=["emotions", "positive", "adjectives"])

        categories = t.get_categories("happy")
        assert len(categories) == 3
        assert set(categories) == {"emotions", "positive", "adjectives"}


class TestWordRemoval:
    """Test word removal functionality."""

    def test_remove_word(self):
        """Test removing a word."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])

        t.remove_word("happy")

        assert "happy" not in t
        assert "happy" not in t.get_synonyms("joyful")
        assert "happy" not in t.get_antonyms("sad")

    def test_remove_nonexistent_word(self):
        """Test removing a word that doesn't exist."""
        t = Thesaurus()

        with pytest.raises(WordNotFoundError):
            t.remove_word("nonexistent")

    def test_remove_word_with_categories(self):
        """Test that removing a word also removes it from categories."""
        t = Thesaurus()
        t.add_word("happy", categories=["emotions"])

        t.remove_word("happy")

        assert "happy" not in t.get_words_in_category("emotions")
        assert "happy" not in t.word_categories

    def test_remove_word_clears_statistics(self):
        """Test that removing a word clears its statistics."""
        t = Thesaurus()
        t.add_word("happy")
        t.get_synonyms("happy")  # Generate stats

        t.remove_word("happy")

        assert "happy" not in t.stats


class TestFuzzySearch:
    """Test fuzzy matching functionality."""

    def test_fuzzy_search_basic(self):
        """Test basic fuzzy search."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("happening")
        t.add_word("sad")

        # Search for typo
        results = t.fuzzy_search("hapy", threshold=0.6)

        # Should find "happy"
        words = [word for word, score in results]
        assert "happy" in words

    def test_fuzzy_search_threshold(self):
        """Test fuzzy search with different thresholds."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("sad")

        # High threshold - exact matches only
        results = t.fuzzy_search("happy", threshold=0.99)
        assert len(results) == 1
        assert results[0][0] == "happy"

        # Lower threshold - more results
        results = t.fuzzy_search("hap", threshold=0.3)
        assert len(results) >= 1

    def test_fuzzy_search_limit(self):
        """Test fuzzy search result limit."""
        t = Thesaurus()
        for i in range(20):
            t.add_word(f"word{i}")

        results = t.fuzzy_search("word", limit=5)
        assert len(results) <= 5

    def test_fuzzy_search_sorted(self):
        """Test that fuzzy search results are sorted by similarity."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("happening")
        t.add_word("hap")

        results = t.fuzzy_search("happy", threshold=0.4)

        # Results should be sorted by similarity (descending)
        scores = [score for word, score in results]
        assert scores == sorted(scores, reverse=True)


class TestAdvancedSearch:
    """Test advanced search functionality."""

    def test_partial_search(self):
        """Test partial/substring search."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("unhappy")
        t.add_word("sad")

        results = t.partial_search("happy")
        assert sorted(results) == ["happy", "unhappy"]

        results = t.partial_search("sad")
        assert results == ["sad"]

    def test_partial_search_empty(self):
        """Test partial search with empty pattern."""
        t = Thesaurus()
        t.add_word("happy")

        results = t.partial_search("")
        assert results == []

    def test_regex_search(self):
        """Test regex pattern search."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("sad")
        t.add_word("big")
        t.add_word("small")

        # Words starting with 's'
        results = t.regex_search("^s")
        assert sorted(results) == ["sad", "small"]

        # Words ending with 'y'
        results = t.regex_search("y$")
        assert results == ["happy"]

        # Words with 'a' in them
        results = t.regex_search(".*a.*")
        assert sorted(results) == ["happy", "sad", "small"]

    def test_regex_search_invalid_pattern(self):
        """Test regex search with invalid pattern."""
        t = Thesaurus()
        t.add_word("happy")

        with pytest.raises(Exception):  # re.error
            t.regex_search("[invalid(")


class TestWordInfo:
    """Test comprehensive word information retrieval."""

    def test_get_word_info(self):
        """Test getting complete word information."""
        t = Thesaurus()
        t.add_word(
            "happy",
            synonyms=["joyful", "cheerful"],
            antonyms=["sad"],
            categories=["emotions", "positive"]
        )
        t.get_synonyms("happy")  # Generate stats

        info = t.get_word_info("happy")

        assert info['word'] == "happy"
        assert sorted(info['synonyms']) == ["cheerful", "joyful"]
        assert info['antonyms'] == ["sad"]
        assert sorted(info['categories']) == ["emotions", "positive"]
        assert info['lookup_count'] == 1

    def test_get_word_info_nonexistent(self):
        """Test getting info for non-existent word."""
        t = Thesaurus()

        with pytest.raises(WordNotFoundError):
            t.get_word_info("nonexistent")


class TestBatchOperations:
    """Test batch operations."""

    def test_batch_add_words_success(self):
        """Test successfully adding multiple words."""
        t = Thesaurus()

        batch_data = [
            {
                'word': 'happy',
                'synonyms': ['joyful'],
                'antonyms': ['sad'],
                'categories': ['emotions']
            },
            {
                'word': 'big',
                'synonyms': ['large'],
                'antonyms': ['small'],
                'categories': ['size']
            }
        ]

        results = t.batch_add_words(batch_data)

        assert len(results['success']) == 2
        assert 'happy' in results['success']
        assert 'big' in results['success']
        assert len(results['failed']) == 0

    def test_batch_add_words_partial_failure(self):
        """Test batch add with some failures."""
        t = Thesaurus()

        batch_data = [
            {'word': 'happy', 'synonyms': ['joyful']},
            {'word': ''},  # Invalid - empty word
            {'word': 'sad', 'synonyms': ['unhappy']}
        ]

        results = t.batch_add_words(batch_data)

        assert 'happy' in results['success']
        assert 'sad' in results['success']
        assert len(results['failed']) == 1

    def test_batch_add_words_empty_list(self):
        """Test batch add with empty list."""
        t = Thesaurus()
        results = t.batch_add_words([])

        assert results['success'] == []
        assert results['failed'] == []


class TestStatistics:
    """Test statistics functionality."""

    def test_get_statistics(self):
        """Test getting comprehensive statistics."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])
        t.add_word("big", categories=["size"])

        stats = t.get_statistics()

        assert stats['total_words'] > 0
        assert stats['total_synonyms'] >= 0
        assert stats['total_antonyms'] >= 0
        assert 'total_categories' in stats
        assert 'total_lookups' in stats
        assert 'metadata' in stats

    def test_clear_statistics(self):
        """Test clearing statistics."""
        t = Thesaurus()
        t.add_word("happy")
        t.get_synonyms("happy")
        t.get_synonyms("happy")

        assert t.stats['happy'] == 2

        t.clear_statistics()

        assert t.stats['happy'] == 0
        assert len(t.stats) == 0

    def test_most_looked_up(self):
        """Test tracking most looked up words."""
        t = Thesaurus()
        t.add_word("happy")
        t.add_word("sad")

        # Look up "happy" more times
        for _ in range(5):
            t.get_synonyms("happy")

        for _ in range(2):
            t.get_synonyms("sad")

        stats = t.get_statistics()
        most_looked = stats['most_looked_up']

        assert most_looked[0][0] == "happy"
        assert most_looked[0][1] == 5


class TestPersistence:
    """Test save/load functionality."""

    def test_save_and_load(self):
        """Test saving and loading thesaurus."""
        t = Thesaurus()
        t.add_word(
            "happy",
            synonyms=["joyful", "cheerful"],
            antonyms=["sad"],
            categories=["emotions"]
        )
        t.add_word("big", synonyms=["large"])

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name

        try:
            t.save(filepath)

            # Load into new instance
            new_t = Thesaurus()
            new_t.load(filepath)

            assert len(new_t) == len(t)
            assert new_t.get_synonyms("happy") == t.get_synonyms("happy", track_stats=False)
            assert new_t.get_antonyms("happy") == t.get_antonyms("happy", track_stats=False)
            assert new_t.get_categories("happy") == t.get_categories("happy")
        finally:
            os.unlink(filepath)

    def test_save_creates_directories(self):
        """Test that save creates parent directories."""
        t = Thesaurus()
        t.add_word("happy")

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "subdir", "thesaurus.json")
            t.save(filepath)

            assert os.path.exists(filepath)

    def test_load_nonexistent_file(self):
        """Test loading from non-existent file."""
        t = Thesaurus()

        with pytest.raises(FileNotFoundError):
            t.load("/nonexistent/path/thesaurus.json")

    def test_load_invalid_json(self):
        """Test loading from invalid JSON file."""
        t = Thesaurus()

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write("invalid json{{{")
            filepath = f.name

        try:
            with pytest.raises(json.JSONDecodeError):
                t.load(filepath)
        finally:
            os.unlink(filepath)

    def test_save_preserves_metadata(self):
        """Test that save/load preserves metadata."""
        t = Thesaurus()
        t.add_word("happy")
        original_version = t.metadata['version']

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name

        try:
            t.save(filepath)
            new_t = Thesaurus()
            new_t.load(filepath)

            assert new_t.metadata['version'] == original_version
        finally:
            os.unlink(filepath)


class TestExport:
    """Test export functionality."""

    def test_export_json(self):
        """Test exporting to JSON."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name

        try:
            t.export_json(filepath)

            with open(filepath, 'r') as f:
                data = json.load(f)

            assert 'happy' in data
            assert 'joyful' in data['happy']['synonyms']
            assert 'sad' in data['happy']['antonyms']
        finally:
            os.unlink(filepath)

    def test_export_json_pretty(self):
        """Test pretty vs compact JSON export."""
        t = Thesaurus()
        t.add_word("happy")

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            pretty_path = f.name

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            compact_path = f.name

        try:
            t.export_json(pretty_path, pretty=True)
            t.export_json(compact_path, pretty=False)

            pretty_size = os.path.getsize(pretty_path)
            compact_size = os.path.getsize(compact_path)

            # Pretty should be larger (has whitespace)
            assert pretty_size > compact_size
        finally:
            os.unlink(pretty_path)
            os.unlink(compact_path)

    def test_export_csv(self):
        """Test exporting to CSV."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"], antonyms=["sad"], categories=["emotions"])

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            filepath = f.name

        try:
            t.export_csv(filepath)

            with open(filepath, 'r') as f:
                content = f.read()

            assert 'Word,Synonyms,Antonyms,Categories' in content
            assert 'happy' in content
            assert 'joyful' in content
        finally:
            os.unlink(filepath)

    def test_export_txt(self):
        """Test exporting to text file."""
        t = Thesaurus()
        t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            filepath = f.name

        try:
            t.export_txt(filepath)

            with open(filepath, 'r') as f:
                content = f.read()

            assert 'THESAURUS DATA' in content
            assert 'happy' in content
            assert 'joyful' in content
            assert 'sad' in content
        finally:
            os.unlink(filepath)


class TestEdgeCases:
    """Test edge cases and special scenarios."""

    def test_empty_thesaurus_operations(self):
        """Test operations on empty thesaurus."""
        t = Thesaurus()

        assert len(t) == 0
        assert t.get_synonyms("anything") == []
        assert t.get_antonyms("anything") == []
        assert t.get_categories("anything") == []
        assert t.partial_search("test") == []
        assert t.fuzzy_search("test") == []

    def test_unicode_words(self):
        """Test handling of unicode/international characters."""
        t = Thesaurus()
        # Note: current implementation only accepts a-z
        # This test documents current behavior
        with pytest.raises(InvalidWordError):
            t.add_word("café")

    def test_very_long_word(self):
        """Test handling of very long words."""
        t = Thesaurus()
        long_word = "a" * 1000

        t.add_word(long_word)
        assert long_word in t

    def test_many_synonyms(self):
        """Test word with many synonyms."""
        t = Thesaurus()
        many_synonyms = [f"synonym{i}" for i in range(100)]

        t.add_word("word", synonyms=many_synonyms)

        synonyms = t.get_synonyms("word")
        assert len(synonyms) == 100

    def test_circular_relationships(self):
        """Test that circular synonym relationships work correctly."""
        t = Thesaurus()

        # Create circular relationship: a -> b -> c -> a
        t.add_synonym("word_a", "word_b")
        t.add_synonym("word_b", "word_c")
        t.add_synonym("word_c", "word_a")

        # All should be synonyms of each other
        assert "word_b" in t.get_synonyms("word_a")
        assert "word_c" in t.get_synonyms("word_a")
        assert "word_a" in t.get_synonyms("word_c")

    def test_metadata_updates(self):
        """Test that metadata is updated on modifications."""
        t = Thesaurus()
        original_modified = t.metadata['modified_at']

        # Add a small delay to ensure timestamp difference
        import time
        time.sleep(0.01)

        t.add_word("happy")

        assert t.metadata['modified_at'] > original_modified


class TestIntegration:
    """Integration tests for complex scenarios."""

    def test_complete_workflow(self):
        """Test a complete workflow with multiple operations."""
        t = Thesaurus()

        # Build a small thesaurus
        t.add_word("happy", synonyms=["joyful", "cheerful"], antonyms=["sad"], categories=["emotions"])
        t.add_word("sad", synonyms=["unhappy"], antonyms=["happy"], categories=["emotions"])
        t.add_word("big", synonyms=["large", "huge"], antonyms=["small"], categories=["size"])

        # Perform searches
        assert len(t.fuzzy_search("hapy")) > 0
        assert len(t.partial_search("app")) > 0

        # Get statistics
        stats = t.get_statistics()
        assert stats['total_words'] >= 3

        # Save and reload
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name

        try:
            t.save(filepath)
            new_t = Thesaurus()
            new_t.load(filepath)

            assert len(new_t) == len(t)

            # Verify data integrity
            assert new_t.get_synonyms("happy") == t.get_synonyms("happy", track_stats=False)
        finally:
            os.unlink(filepath)

    def test_large_dataset(self):
        """Test with a larger dataset."""
        t = Thesaurus()

        # Add many words
        for i in range(100):
            t.add_word(
                f"word{i}",
                synonyms=[f"syn{i}a", f"syn{i}b"],
                antonyms=[f"ant{i}"],
                categories=[f"category{i % 10}"]
            )

        assert len(t) > 100  # Words + synonyms + antonyms
        stats = t.get_statistics()
        assert stats['total_words'] > 100
        assert stats['total_categories'] == 10

    def test_realistic_thesaurus(self):
        """Test with realistic thesaurus data."""
        t = Thesaurus()

        # Add realistic emotion words
        emotions = {
            'happy': {
                'synonyms': ['joyful', 'cheerful', 'delighted', 'pleased', 'content'],
                'antonyms': ['sad', 'unhappy', 'miserable', 'depressed'],
                'categories': ['emotions', 'positive']
            },
            'sad': {
                'synonyms': ['unhappy', 'sorrowful', 'dejected', 'melancholy'],
                'antonyms': ['happy', 'joyful', 'cheerful'],
                'categories': ['emotions', 'negative']
            },
            'angry': {
                'synonyms': ['mad', 'furious', 'irate', 'enraged'],
                'antonyms': ['calm', 'peaceful', 'serene'],
                'categories': ['emotions', 'negative']
            },
            'calm': {
                'synonyms': ['peaceful', 'serene', 'tranquil', 'composed'],
                'antonyms': ['angry', 'agitated', 'disturbed'],
                'categories': ['emotions', 'positive']
            }
        }

        for word, data in emotions.items():
            t.add_word(
                word,
                synonyms=data['synonyms'],
                antonyms=data['antonyms'],
                categories=data['categories']
            )

        # Test category queries
        positive_emotions = t.get_words_in_category('positive')
        negative_emotions = t.get_words_in_category('negative')

        assert 'happy' in positive_emotions
        assert 'calm' in positive_emotions
        assert 'sad' in negative_emotions
        assert 'angry' in negative_emotions

        # Test comprehensive word info
        happy_info = t.get_word_info('happy')
        assert len(happy_info['synonyms']) >= 5
        assert len(happy_info['antonyms']) >= 3


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
