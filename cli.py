#!/usr/bin/env python3
"""
Command-line interface for the Thesaurus library.
Provides a full-featured CLI for managing and querying the thesaurus.
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional
from thesaurus import Thesaurus, ThesaurusError, WordNotFoundError, InvalidWordError


DEFAULT_THESAURUS_FILE = Path.home() / ".thesaurus.json"


class ThesaurusCLI:
    """Command-line interface for Thesaurus operations."""

    def __init__(self, thesaurus_file: Optional[Path] = None):
        """Initialize CLI with thesaurus file path."""
        self.thesaurus_file = thesaurus_file or DEFAULT_THESAURUS_FILE
        self.thesaurus = Thesaurus()

        # Load existing thesaurus if available
        if self.thesaurus_file.exists():
            try:
                self.thesaurus.load(str(self.thesaurus_file))
            except Exception as e:
                print(f"Warning: Could not load thesaurus: {e}", file=sys.stderr)

    def save(self):
        """Save the thesaurus to file."""
        try:
            self.thesaurus.save(str(self.thesaurus_file))
        except Exception as e:
            print(f"Error saving thesaurus: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_add(self, args):
        """Add a word to the thesaurus."""
        try:
            synonyms = args.synonyms if args.synonyms else None
            antonyms = args.antonyms if args.antonyms else None
            categories = args.categories if args.categories else None

            self.thesaurus.add_word(
                args.word,
                synonyms=synonyms,
                antonyms=antonyms,
                categories=categories
            )

            print(f"✓ Added '{args.word}' to thesaurus")

            if synonyms:
                print(f"  Synonyms: {', '.join(synonyms)}")
            if antonyms:
                print(f"  Antonyms: {', '.join(antonyms)}")
            if categories:
                print(f"  Categories: {', '.join(categories)}")

            if not args.no_save:
                self.save()

        except InvalidWordError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_remove(self, args):
        """Remove a word from the thesaurus."""
        try:
            self.thesaurus.remove_word(args.word)
            print(f"✓ Removed '{args.word}' from thesaurus")

            if not args.no_save:
                self.save()

        except (InvalidWordError, WordNotFoundError) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_synonyms(self, args):
        """Get synonyms for a word."""
        try:
            synonyms = self.thesaurus.get_synonyms(args.word)

            if synonyms:
                print(f"Synonyms for '{args.word}':")
                for syn in synonyms:
                    print(f"  - {syn}")
            else:
                if args.word not in self.thesaurus:
                    print(f"Word '{args.word}' not found in thesaurus")
                else:
                    print(f"No synonyms found for '{args.word}'")

            if not args.no_save:
                self.save()  # Save to update statistics

        except InvalidWordError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_antonyms(self, args):
        """Get antonyms for a word."""
        try:
            antonyms = self.thesaurus.get_antonyms(args.word)

            if antonyms:
                print(f"Antonyms for '{args.word}':")
                for ant in antonyms:
                    print(f"  - {ant}")
            else:
                if args.word not in self.thesaurus:
                    print(f"Word '{args.word}' not found in thesaurus")
                else:
                    print(f"No antonyms found for '{args.word}'")

            if not args.no_save:
                self.save()  # Save to update statistics

        except InvalidWordError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_info(self, args):
        """Get comprehensive information about a word."""
        try:
            info = self.thesaurus.get_word_info(args.word)

            print(f"Word: {info['word']}")
            print("=" * 50)

            if info['synonyms']:
                print(f"Synonyms: {', '.join(info['synonyms'])}")
            else:
                print("Synonyms: (none)")

            if info['antonyms']:
                print(f"Antonyms: {', '.join(info['antonyms'])}")
            else:
                print("Antonyms: (none)")

            if info['categories']:
                print(f"Categories: {', '.join(info['categories'])}")
            else:
                print("Categories: (none)")

            print(f"Lookup count: {info['lookup_count']}")

        except (InvalidWordError, WordNotFoundError) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_search(self, args):
        """Search for words using various methods."""
        if args.fuzzy:
            results = self.thesaurus.fuzzy_search(
                args.query,
                threshold=args.threshold,
                limit=args.limit
            )

            if results:
                print(f"Fuzzy search results for '{args.query}':")
                for word, score in results:
                    print(f"  {word} (similarity: {score:.2f})")
            else:
                print(f"No fuzzy matches found for '{args.query}'")

        elif args.regex:
            try:
                results = self.thesaurus.regex_search(args.query)

                if results:
                    print(f"Regex search results for pattern '{args.query}':")
                    for word in results[:args.limit]:
                        print(f"  - {word}")
                    if len(results) > args.limit:
                        print(f"  ... and {len(results) - args.limit} more")
                else:
                    print(f"No matches found for pattern '{args.query}'")
            except Exception as e:
                print(f"Error: Invalid regex pattern: {e}", file=sys.stderr)
                sys.exit(1)

        else:  # Partial search (default)
            results = self.thesaurus.partial_search(args.query)

            if results:
                print(f"Partial search results for '{args.query}':")
                for word in results[:args.limit]:
                    print(f"  - {word}")
                if len(results) > args.limit:
                    print(f"  ... and {len(results) - args.limit} more")
            else:
                print(f"No matches found for '{args.query}'")

    def cmd_category(self, args):
        """Work with categories."""
        if args.list:
            # List all categories
            stats = self.thesaurus.get_statistics()
            categories = sorted(self.thesaurus.categories.keys())

            if categories:
                print(f"Categories ({stats['total_categories']} total):")
                for cat in categories:
                    word_count = len(self.thesaurus.get_words_in_category(cat))
                    print(f"  - {cat} ({word_count} words)")
            else:
                print("No categories defined")

        elif args.words:
            # Show words in category
            words = self.thesaurus.get_words_in_category(args.words)

            if words:
                print(f"Words in category '{args.words}':")
                for word in words:
                    print(f"  - {word}")
            else:
                print(f"No words in category '{args.words}'")

        elif args.add:
            # Add word to category
            try:
                word, category = args.add
                self.thesaurus.add_to_category(word, category)
                print(f"✓ Added '{word}' to category '{category}'")

                if not args.no_save:
                    self.save()
            except InvalidWordError as e:
                print(f"Error: {e}", file=sys.stderr)
                sys.exit(1)

    def cmd_stats(self, args):
        """Show thesaurus statistics."""
        stats = self.thesaurus.get_statistics()

        print("Thesaurus Statistics")
        print("=" * 50)
        print(f"Total words: {stats['total_words']}")
        print(f"Total synonyms: {stats['total_synonyms']}")
        print(f"Total antonyms: {stats['total_antonyms']}")
        print(f"Total categories: {stats['total_categories']}")
        print(f"Total lookups: {stats['total_lookups']}")
        print(f"Version: {stats['metadata']['version']}")

        if args.verbose:
            print(f"\nCreated: {stats['metadata']['created_at']}")
            print(f"Modified: {stats['metadata']['modified_at']}")

        if stats['most_looked_up']:
            print("\nMost looked up words:")
            for word, count in stats['most_looked_up'][:10]:
                print(f"  {word}: {count} lookups")

    def cmd_export(self, args):
        """Export thesaurus to various formats."""
        try:
            output_path = args.output

            if args.format == 'json':
                self.thesaurus.export_json(output_path, pretty=not args.compact)
                print(f"✓ Exported to JSON: {output_path}")

            elif args.format == 'csv':
                self.thesaurus.export_csv(output_path)
                print(f"✓ Exported to CSV: {output_path}")

            elif args.format == 'txt':
                self.thesaurus.export_txt(output_path)
                print(f"✓ Exported to TXT: {output_path}")

        except Exception as e:
            print(f"Error exporting: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_import(self, args):
        """Import words from JSON file."""
        try:
            with open(args.file, 'r') as f:
                data = json.load(f)

            if args.batch:
                # Expect batch format
                if isinstance(data, list):
                    results = self.thesaurus.batch_add_words(data)
                    print(f"✓ Successfully added: {len(results['success'])} words")
                    if results['failed']:
                        print(f"✗ Failed: {len(results['failed'])} words")
                        if args.verbose:
                            for error in results['failed']:
                                print(f"  - {error}")
                else:
                    print("Error: Batch import expects a JSON array", file=sys.stderr)
                    sys.exit(1)
            else:
                # Standard format from export_json
                count = 0
                for word, word_data in data.items():
                    try:
                        self.thesaurus.add_word(
                            word,
                            synonyms=word_data.get('synonyms'),
                            antonyms=word_data.get('antonyms'),
                            categories=word_data.get('categories')
                        )
                        count += 1
                    except Exception as e:
                        if args.verbose:
                            print(f"Warning: Could not add '{word}': {e}", file=sys.stderr)

                print(f"✓ Imported {count} words")

            if not args.no_save:
                self.save()

        except FileNotFoundError:
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON file: {e}", file=sys.stderr)
            sys.exit(1)

    def cmd_clear(self, args):
        """Clear the thesaurus or statistics."""
        if args.stats_only:
            self.thesaurus.clear_statistics()
            print("✓ Statistics cleared")
        else:
            if not args.force:
                response = input("Are you sure you want to clear the entire thesaurus? (yes/no): ")
                if response.lower() != 'yes':
                    print("Cancelled")
                    return

            self.thesaurus = Thesaurus()
            print("✓ Thesaurus cleared")

        if not args.no_save:
            self.save()

    def cmd_list(self, args):
        """List all words in the thesaurus."""
        words = sorted(self.thesaurus.words.keys())

        if not words:
            print("Thesaurus is empty")
            return

        print(f"Words in thesaurus ({len(words)} total):")

        if args.detailed:
            for word in words[:args.limit]:
                synonyms = self.thesaurus.get_synonyms(word, track_stats=False)
                antonyms = self.thesaurus.get_antonyms(word, track_stats=False)
                print(f"\n{word}")
                if synonyms:
                    print(f"  Synonyms: {', '.join(synonyms)}")
                if antonyms:
                    print(f"  Antonyms: {', '.join(antonyms)}")
        else:
            for word in words[:args.limit]:
                print(f"  - {word}")

        if len(words) > args.limit:
            print(f"\n... and {len(words) - args.limit} more")
            print(f"Use --limit to see more or --detailed for full information")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Advanced Thesaurus - Manage and query your personal thesaurus",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s add happy --synonyms joyful cheerful --antonyms sad
  %(prog)s synonyms happy
  %(prog)s search --fuzzy hapy
  %(prog)s stats
  %(prog)s export output.json --format json
        """
    )

    parser.add_argument(
        '-f', '--file',
        dest='thesaurus_file',
        type=Path,
        help=f'Thesaurus file to use (default: {DEFAULT_THESAURUS_FILE})'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add word command
    parser_add = subparsers.add_parser('add', help='Add a word to the thesaurus')
    parser_add.add_argument('word', help='Word to add')
    parser_add.add_argument('-s', '--synonyms', nargs='+', help='Synonyms')
    parser_add.add_argument('-a', '--antonyms', nargs='+', help='Antonyms')
    parser_add.add_argument('-c', '--categories', nargs='+', help='Categories')
    parser_add.add_argument('--no-save', action='store_true', help="Don't save after operation")

    # Remove word command
    parser_remove = subparsers.add_parser('remove', help='Remove a word from the thesaurus')
    parser_remove.add_argument('word', help='Word to remove')
    parser_remove.add_argument('--no-save', action='store_true', help="Don't save after operation")

    # Get synonyms command
    parser_syn = subparsers.add_parser('synonyms', help='Get synonyms for a word')
    parser_syn.add_argument('word', help='Word to look up')
    parser_syn.add_argument('--no-save', action='store_true', help="Don't save statistics")

    # Get antonyms command
    parser_ant = subparsers.add_parser('antonyms', help='Get antonyms for a word')
    parser_ant.add_argument('word', help='Word to look up')
    parser_ant.add_argument('--no-save', action='store_true', help="Don't save statistics")

    # Get word info command
    parser_info = subparsers.add_parser('info', help='Get comprehensive word information')
    parser_info.add_argument('word', help='Word to look up')

    # Search command
    parser_search = subparsers.add_parser('search', help='Search for words')
    parser_search.add_argument('query', help='Search query')
    parser_search.add_argument('--fuzzy', action='store_true', help='Use fuzzy matching')
    parser_search.add_argument('--regex', action='store_true', help='Use regex matching')
    parser_search.add_argument('--threshold', type=float, default=0.6, help='Fuzzy match threshold (0.0-1.0)')
    parser_search.add_argument('--limit', type=int, default=20, help='Maximum results')

    # Category command
    parser_cat = subparsers.add_parser('category', help='Manage categories')
    parser_cat.add_argument('--list', action='store_true', help='List all categories')
    parser_cat.add_argument('--words', metavar='CATEGORY', help='Show words in category')
    parser_cat.add_argument('--add', nargs=2, metavar=('WORD', 'CATEGORY'), help='Add word to category')
    parser_cat.add_argument('--no-save', action='store_true', help="Don't save after operation")

    # Statistics command
    parser_stats = subparsers.add_parser('stats', help='Show thesaurus statistics')
    parser_stats.add_argument('-v', '--verbose', action='store_true', help='Show detailed statistics')

    # Export command
    parser_export = subparsers.add_parser('export', help='Export thesaurus')
    parser_export.add_argument('output', help='Output file path')
    parser_export.add_argument('--format', choices=['json', 'csv', 'txt'], default='json', help='Export format')
    parser_export.add_argument('--compact', action='store_true', help='Compact JSON (no whitespace)')

    # Import command
    parser_import = subparsers.add_parser('import', help='Import words from JSON')
    parser_import.add_argument('file', help='JSON file to import')
    parser_import.add_argument('--batch', action='store_true', help='Use batch import format')
    parser_import.add_argument('-v', '--verbose', action='store_true', help='Show import details')
    parser_import.add_argument('--no-save', action='store_true', help="Don't save after import")

    # Clear command
    parser_clear = subparsers.add_parser('clear', help='Clear thesaurus or statistics')
    parser_clear.add_argument('--stats-only', action='store_true', help='Clear only statistics')
    parser_clear.add_argument('--force', action='store_true', help='Skip confirmation')
    parser_clear.add_argument('--no-save', action='store_true', help="Don't save after clearing")

    # List command
    parser_list = subparsers.add_parser('list', help='List all words')
    parser_list.add_argument('--detailed', action='store_true', help='Show detailed information')
    parser_list.add_argument('--limit', type=int, default=50, help='Maximum words to show')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Initialize CLI
    cli = ThesaurusCLI(args.thesaurus_file)

    # Dispatch to appropriate command handler
    command_map = {
        'add': cli.cmd_add,
        'remove': cli.cmd_remove,
        'synonyms': cli.cmd_synonyms,
        'antonyms': cli.cmd_antonyms,
        'info': cli.cmd_info,
        'search': cli.cmd_search,
        'category': cli.cmd_category,
        'stats': cli.cmd_stats,
        'export': cli.cmd_export,
        'import': cli.cmd_import,
        'clear': cli.cmd_clear,
        'list': cli.cmd_list,
    }

    handler = command_map.get(args.command)
    if handler:
        handler(args)
    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
