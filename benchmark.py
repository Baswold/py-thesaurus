#!/usr/bin/env python3
"""
Performance benchmarking script for the Thesaurus library.
Tests various operations and reports timing information.
"""

import time
import statistics
import tempfile
import os
from typing import Callable, List, Tuple
from thesaurus import Thesaurus


class BenchmarkRunner:
    """Run and report on thesaurus performance benchmarks."""

    def __init__(self):
        self.results = []

    def benchmark(
        self,
        name: str,
        func: Callable,
        iterations: int = 100
    ) -> Tuple[float, float, float]:
        """
        Benchmark a function over multiple iterations.

        Args:
            name: Descriptive name for the benchmark
            func: Function to benchmark
            iterations: Number of iterations to run

        Returns:
            Tuple of (min_time, avg_time, max_time) in seconds
        """
        times = []

        # Warm-up run
        func()

        # Benchmark runs
        for _ in range(iterations):
            start = time.perf_counter()
            func()
            end = time.perf_counter()
            times.append(end - start)

        min_time = min(times)
        avg_time = statistics.mean(times)
        max_time = max(times)
        median_time = statistics.median(times)
        stddev = statistics.stdev(times) if len(times) > 1 else 0

        self.results.append({
            'name': name,
            'min': min_time,
            'avg': avg_time,
            'max': max_time,
            'median': median_time,
            'stddev': stddev,
            'iterations': iterations
        })

        return min_time, avg_time, max_time

    def print_results(self):
        """Print benchmark results in a formatted table."""
        print("\n" + "=" * 80)
        print("THESAURUS PERFORMANCE BENCHMARK RESULTS")
        print("=" * 80)
        print(f"{'Benchmark':<40} {'Min (ms)':<12} {'Avg (ms)':<12} {'Max (ms)':<12}")
        print("-" * 80)

        for result in self.results:
            name = result['name']
            min_ms = result['min'] * 1000
            avg_ms = result['avg'] * 1000
            max_ms = result['max'] * 1000

            print(f"{name:<40} {min_ms:>10.4f}  {avg_ms:>10.4f}  {max_ms:>10.4f}")

        print("=" * 80)
        print()


def run_benchmarks():
    """Run all benchmark tests."""
    runner = BenchmarkRunner()

    print("Starting benchmarks...")
    print("This may take a few minutes...")

    # ==================== Basic Operations ====================

    # Benchmark: Add single word
    t = Thesaurus()

    def add_word():
        t_temp = Thesaurus()
        t_temp.add_word("happy", synonyms=["joyful", "cheerful"])

    runner.benchmark("Add single word with 2 synonyms", add_word, iterations=1000)

    # Benchmark: Add word with many synonyms
    def add_word_many_synonyms():
        t_temp = Thesaurus()
        t_temp.add_word("word", synonyms=[f"syn{i}" for i in range(20)])

    runner.benchmark("Add word with 20 synonyms", add_word_many_synonyms, iterations=1000)

    # Build a thesaurus for subsequent tests
    print("  Building test thesaurus...")
    test_thesaurus = Thesaurus()
    for i in range(1000):
        test_thesaurus.add_word(
            f"word{i}",
            synonyms=[f"syn{i}a", f"syn{i}b", f"syn{i}c"],
            antonyms=[f"ant{i}"],
            categories=[f"cat{i % 10}"]
        )

    # Benchmark: Get synonyms (existing word)
    def get_synonyms():
        test_thesaurus.get_synonyms("word500", track_stats=False)

    runner.benchmark("Get synonyms (1000 word thesaurus)", get_synonyms, iterations=1000)

    # Benchmark: Get antonyms
    def get_antonyms():
        test_thesaurus.get_antonyms("word500", track_stats=False)

    runner.benchmark("Get antonyms (1000 word thesaurus)", get_antonyms, iterations=1000)

    # Benchmark: Check if word exists
    def word_exists():
        _ = "word500" in test_thesaurus

    runner.benchmark("Check word existence", word_exists, iterations=1000)

    # ==================== Search Operations ====================

    # Benchmark: Fuzzy search
    def fuzzy_search():
        test_thesaurus.fuzzy_search("word50", threshold=0.7, limit=10)

    runner.benchmark("Fuzzy search (10 results)", fuzzy_search, iterations=100)

    # Benchmark: Partial search
    def partial_search():
        test_thesaurus.partial_search("word5")

    runner.benchmark("Partial search", partial_search, iterations=100)

    # Benchmark: Regex search
    def regex_search():
        test_thesaurus.regex_search("^word5")

    runner.benchmark("Regex search", regex_search, iterations=100)

    # ==================== Category Operations ====================

    # Benchmark: Get categories for word
    def get_categories():
        test_thesaurus.get_categories("word500")

    runner.benchmark("Get categories for word", get_categories, iterations=1000)

    # Benchmark: Get words in category
    def get_words_in_category():
        test_thesaurus.get_words_in_category("cat5")

    runner.benchmark("Get words in category", get_words_in_category, iterations=1000)

    # ==================== Batch Operations ====================

    # Benchmark: Batch add words
    batch_data = [
        {
            'word': f'batch{i}',
            'synonyms': [f'bsyn{i}a', f'bsyn{i}b'],
            'antonyms': [f'bant{i}'],
            'categories': ['batch']
        }
        for i in range(50)
    ]

    def batch_add():
        t_temp = Thesaurus()
        t_temp.batch_add_words(batch_data)

    runner.benchmark("Batch add 50 words", batch_add, iterations=100)

    # ==================== Persistence ====================

    # Benchmark: Save to file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as f:
        temp_file = f.name

    def save_thesaurus():
        test_thesaurus.save(temp_file)

    runner.benchmark("Save to JSON (1000 words)", save_thesaurus, iterations=50)

    # Benchmark: Load from file
    def load_thesaurus():
        t_temp = Thesaurus()
        t_temp.load(temp_file)

    runner.benchmark("Load from JSON (1000 words)", load_thesaurus, iterations=50)

    # Clean up
    os.unlink(temp_file)

    # ==================== Export Operations ====================

    # Benchmark: Export to JSON
    with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as f:
        export_json = f.name

    def export_json_op():
        test_thesaurus.export_json(export_json)

    runner.benchmark("Export to JSON (1000 words)", export_json_op, iterations=50)
    os.unlink(export_json)

    # Benchmark: Export to CSV
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as f:
        export_csv = f.name

    def export_csv_op():
        test_thesaurus.export_csv(export_csv)

    runner.benchmark("Export to CSV (1000 words)", export_csv_op, iterations=50)
    os.unlink(export_csv)

    # ==================== Statistics ====================

    # Benchmark: Get statistics
    def get_statistics():
        test_thesaurus.get_statistics()

    runner.benchmark("Get statistics", get_statistics, iterations=1000)

    # ==================== Complex Operations ====================

    # Benchmark: Get comprehensive word info
    def get_word_info():
        test_thesaurus.get_word_info("word500")

    runner.benchmark("Get comprehensive word info", get_word_info, iterations=1000)

    # Benchmark: Remove word
    def remove_word():
        t_temp = Thesaurus()
        t_temp.add_word("temp", synonyms=["a", "b", "c"])
        t_temp.remove_word("temp")

    runner.benchmark("Remove word with relationships", remove_word, iterations=1000)

    # ==================== Large Dataset ====================

    print("  Building large test thesaurus (5000 words)...")
    large_thesaurus = Thesaurus()
    for i in range(5000):
        large_thesaurus.add_word(
            f"large{i}",
            synonyms=[f"lsyn{i}a", f"lsyn{i}b"],
            antonyms=[f"lant{i}"]
        )

    # Benchmark: Fuzzy search on large dataset
    def fuzzy_search_large():
        large_thesaurus.fuzzy_search("large250", threshold=0.7, limit=10)

    runner.benchmark("Fuzzy search (5000 word thesaurus)", fuzzy_search_large, iterations=50)

    # Benchmark: Partial search on large dataset
    def partial_search_large():
        large_thesaurus.partial_search("large25")

    runner.benchmark("Partial search (5000 word thesaurus)", partial_search_large, iterations=50)

    # Print all results
    runner.print_results()

    # Additional analysis
    print("\nPerformance Analysis:")
    print("-" * 80)

    # Calculate operations per second
    for result in runner.results:
        ops_per_sec = 1.0 / result['avg'] if result['avg'] > 0 else 0
        print(f"{result['name']:<40} {ops_per_sec:>10.0f} ops/sec")

    print("=" * 80)


def run_memory_benchmark():
    """Run memory usage benchmark."""
    import sys

    print("\n" + "=" * 80)
    print("MEMORY USAGE BENCHMARK")
    print("=" * 80)

    # Test memory usage with different sizes
    sizes = [100, 500, 1000, 5000]

    for size in sizes:
        t = Thesaurus()
        for i in range(size):
            t.add_word(
                f"word{i}",
                synonyms=[f"syn{i}a", f"syn{i}b", f"syn{i}c"],
                antonyms=[f"ant{i}"],
                categories=[f"cat{i % 10}"]
            )

        # Rough memory estimate
        size_bytes = sys.getsizeof(t.words)
        size_bytes += sys.getsizeof(t.antonyms)
        size_bytes += sys.getsizeof(t.categories)

        print(f"{size:>5} words: ~{size_bytes / 1024:.2f} KB (approximate)")

    print("=" * 80)


if __name__ == "__main__":
    print("\nThesaurus Performance Benchmark Suite")
    print("======================================\n")

    run_benchmarks()
    run_memory_benchmark()

    print("\nBenchmark complete!")
