#!/usr/bin/env python3
"""
Basic usage examples for the Thesaurus library.
Demonstrates common operations and features.
"""

from thesaurus import Thesaurus


def example_1_basic_operations():
    """Example 1: Basic add, lookup, and remove operations."""
    print("=" * 60)
    print("Example 1: Basic Operations")
    print("=" * 60)

    # Create a new thesaurus
    t = Thesaurus()

    # Add words
    t.add_word("happy", synonyms=["joyful", "cheerful"])
    t.add_word("sad", antonyms=["happy"])

    # Look up synonyms
    print(f"Synonyms for 'happy': {t.get_synonyms('happy')}")
    print(f"Antonyms for 'happy': {t.get_antonyms('happy')}")

    # Remove a word
    t.remove_word("sad")
    print(f"After removing 'sad': {len(t)} words remain")
    print()


def example_2_categories():
    """Example 2: Using categories to organize words."""
    print("=" * 60)
    print("Example 2: Categories")
    print("=" * 60)

    t = Thesaurus()

    # Add words with categories
    t.add_word("happy", categories=["emotions", "positive"])
    t.add_word("sad", categories=["emotions", "negative"])
    t.add_word("big", categories=["size"])

    # Query by category
    emotions = t.get_words_in_category("emotions")
    print(f"Words in 'emotions' category: {emotions}")

    # Get categories for a word
    categories = t.get_categories("happy")
    print(f"Categories for 'happy': {categories}")
    print()


def example_3_fuzzy_search():
    """Example 3: Fuzzy search for typo tolerance."""
    print("=" * 60)
    print("Example 3: Fuzzy Search")
    print("=" * 60)

    t = Thesaurus()
    t.add_word("happy", synonyms=["joyful", "cheerful"])
    t.add_word("happening")
    t.add_word("hardware")

    # Search with typo
    results = t.fuzzy_search("hapy", threshold=0.6)
    print("Fuzzy search for 'hapy' (typo):")
    for word, score in results:
        print(f"  {word}: {score:.2f} similarity")
    print()


def example_4_persistence():
    """Example 4: Save and load thesaurus."""
    print("=" * 60)
    print("Example 4: Persistence")
    print("=" * 60)

    # Create and populate thesaurus
    t = Thesaurus()
    t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])
    t.add_word("big", synonyms=["large"], antonyms=["small"])

    # Save to file
    t.save("/tmp/my_thesaurus.json")
    print("✓ Saved to /tmp/my_thesaurus.json")

    # Load into new instance
    new_t = Thesaurus()
    new_t.load("/tmp/my_thesaurus.json")
    print(f"✓ Loaded {len(new_t)} words from file")
    print()


def example_5_batch_operations():
    """Example 5: Batch add multiple words."""
    print("=" * 60)
    print("Example 5: Batch Operations")
    print("=" * 60)

    t = Thesaurus()

    # Prepare batch data
    words = [
        {
            "word": "happy",
            "synonyms": ["joyful", "cheerful"],
            "antonyms": ["sad"],
            "categories": ["emotions"]
        },
        {
            "word": "big",
            "synonyms": ["large", "huge"],
            "antonyms": ["small"],
            "categories": ["size"]
        },
        {
            "word": "fast",
            "synonyms": ["quick", "rapid"],
            "antonyms": ["slow"],
            "categories": ["speed"]
        }
    ]

    # Batch add
    results = t.batch_add_words(words)
    print(f"✓ Successfully added: {len(results['success'])} words")
    print(f"✗ Failed: {len(results['failed'])} words")
    print()


def example_6_statistics():
    """Example 6: Track usage statistics."""
    print("=" * 60)
    print("Example 6: Statistics")
    print("=" * 60)

    t = Thesaurus()
    t.add_word("happy", synonyms=["joyful", "cheerful"])

    # Generate some lookups
    for _ in range(5):
        t.get_synonyms("happy")

    # Get statistics
    stats = t.get_statistics()
    print(f"Total words: {stats['total_words']}")
    print(f"Total lookups: {stats['total_lookups']}")
    print(f"Most looked up: {stats['most_looked_up']}")
    print()


def example_7_advanced_search():
    """Example 7: Advanced search with regex and partial matching."""
    print("=" * 60)
    print("Example 7: Advanced Search")
    print("=" * 60)

    t = Thesaurus()
    t.add_word("happy")
    t.add_word("happening")
    t.add_word("sad")
    t.add_word("slowly")

    # Partial search
    print("Partial search for 'app':")
    print(f"  {t.partial_search('app')}")

    # Regex search
    print("Regex search for words starting with 's':")
    print(f"  {t.regex_search('^s')}")

    print("Regex search for words ending with 'y':")
    print(f"  {t.regex_search('y$')}")
    print()


def example_8_export():
    """Example 8: Export to different formats."""
    print("=" * 60)
    print("Example 8: Export")
    print("=" * 60)

    t = Thesaurus()
    t.add_word("happy", synonyms=["joyful"], antonyms=["sad"])
    t.add_word("big", synonyms=["large"], antonyms=["small"])

    # Export to different formats
    t.export_json("/tmp/thesaurus.json")
    print("✓ Exported to JSON: /tmp/thesaurus.json")

    t.export_csv("/tmp/thesaurus.csv")
    print("✓ Exported to CSV: /tmp/thesaurus.csv")

    t.export_txt("/tmp/thesaurus.txt")
    print("✓ Exported to TXT: /tmp/thesaurus.txt")
    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("THESAURUS LIBRARY - USAGE EXAMPLES")
    print("=" * 60)
    print()

    example_1_basic_operations()
    example_2_categories()
    example_3_fuzzy_search()
    example_4_persistence()
    example_5_batch_operations()
    example_6_statistics()
    example_7_advanced_search()
    example_8_export()

    print("=" * 60)
    print("All examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
