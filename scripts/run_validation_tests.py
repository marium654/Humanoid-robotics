#!/usr/bin/env python3
"""
Script to run the RAG pipeline validation tests

This script orchestrates the execution of all validation tests
for the RAG pipeline, including accuracy, performance, and metadata integrity.
"""
import sys
import os
import argparse
import logging
from pathlib import Path

# Add src to path to import modules
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from rag_validation.test_runner import TestRunner


def setup_logging(debug: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


def main():
    parser = argparse.ArgumentParser(description='Run RAG Pipeline Validation Tests')
    parser.add_argument('--top-k', type=int, default=5, help='Number of top results to retrieve (default: 5)')
    parser.add_argument('--test-category', choices=['accuracy', 'performance', 'metadata', 'all'],
                       default='all', help='Category of tests to run (default: all)')
    parser.add_argument('--query-limit', type=int, default=None,
                       help='Limit number of queries to test (default: all)')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.debug)

    # Create test runner
    runner = TestRunner(top_k=args.top_k)

    # Run tests based on category
    if args.test_category == 'accuracy':
        results = runner.run_accuracy_tests(query_limit=args.query_limit)
    elif args.test_category == 'performance':
        results = runner.run_performance_tests(query_limit=args.query_limit)
    elif args.test_category == 'metadata':
        results = runner.run_metadata_tests(query_limit=args.query_limit)
    else:  # 'all'
        results = runner.run_all_tests(query_limit=args.query_limit)

    # Print results summary
    print("\n" + "="*60)
    print("VALIDATION TEST RESULTS SUMMARY")
    print("="*60)

    for test_type, result in results.items():
        print(f"\n{test_type.upper()} TESTS:")
        print(f"  Total Tests: {result.get('total_tests', 0)}")
        print(f"  Passed: {result.get('passed_tests', 0)}")
        print(f"  Failed: {result.get('failed_tests', 0)}")
        print(f"  Pass Rate: {result.get('pass_rate', 0):.2%}")

        if 'metrics' in result:
            print("  Metrics:")
            for metric_name, value in result['metrics'].items():
                if isinstance(value, float):
                    print(f"    {metric_name}: {value:.4f}")
                else:
                    print(f"    {metric_name}: {value}")

    # Determine overall success
    all_passed = all(
        result.get('pass_rate', 0) >= 0.95  # Using 95% threshold as per spec
        for result in results.values()
        if 'pass_rate' in result
    )

    print(f"\nOVERALL VALIDATION: {'PASSED' if all_passed else 'FAILED'}")

    # Exit with appropriate code
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()