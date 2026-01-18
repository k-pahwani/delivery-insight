"""
Demo Script for Delivery Failure Analysis System

This script demonstrates all 6 example use cases and validates the system.
Designed for smooth video recording with clear output and error handling.
"""

import sys
import os
import json
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataAggregator
from src.analysis.root_cause_analyzer import RootCauseAnalyzer
from src.queries.natural_language_processor import NaturalLanguageQueryProcessor

# OpenAI API key from environment variable
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY environment variable not set. "
        "Please set it before running: export OPENAI_API_KEY='your-api-key'"
    )

# 6 Example Use Cases
USE_CASES = [
    {
        "id": "001",
        "query": "Why were deliveries delayed in Mumbai yesterday?",
        "description": "City-specific delay analysis for yesterday",
    },
    {
        "id": "002",
        "query": "Why did client 337 orders fail in the past week?",
        "description": "Client-specific failure analysis",
    },
    {
        "id": "003",
        "query": "Explain the top reasons for delivery failures linked to Warehouse 9 in August?",
        "description": "Warehouse-specific failure analysis for August",
    },
    {
        "id": "004",
        "query": "Compare delivery failure causes between Mumbai and Delhi last month?",
        "description": "City comparison analysis",
    },
    {
        "id": "005",
        "query": "What are the likely causes of delivery failures during the festival period, and how should we prepare?",
        "description": "Festival period risk analysis and preparation",
    },
    {
        "id": "006",
        "query": "If we onboard Client Y with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?",
        "description": "New client onboarding risk assessment",
    },
]


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def print_section(text):
    """Print formatted section."""
    print("\n" + "-" * 80)
    print(f"  {text}")
    print("-" * 80 + "\n")


def print_result(result, use_case):
    """Print formatted query result."""
    print(f"QUERY: {use_case['query']}")
    print(f"DESCRIPTION: {use_case['description']}\n")

    if "error" in result:
        print(f"❌ ERROR: {result['error']}")
        print(f"INSIGHT: {result.get('insight', 'No insight available')}")
        return False

    print("INSIGHT:")
    print("-" * 80)
    insight = result.get("insight", "No insight generated.")
    print(insight)
    print("-" * 80)

    recommendations = result.get("recommendations", [])
    if recommendations:
        print("\nRECOMMENDATIONS:")
        print("-" * 80)
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
        print("-" * 80)

    data_summary = result.get("data_summary", {})
    if data_summary:
        print("\nDATA SUMMARY:")
        for key, value in data_summary.items():
            print(f"  - {key}: {value}")

    return True


def run_demo():
    """Run the complete demo."""
    print_header("DELIVERY FAILURE ANALYSIS SYSTEM - DEMO")

    # Step 1: Initialize system
    print_section("STEP 1: Initializing System")
    print("Loading and aggregating data...")
    try:
        aggregator = DataAggregator()
        if not aggregator.load_all_data():
            print("❌ ERROR: Failed to load data files")
            return False
        aggregated_df = aggregator.aggregate_data()
        if not aggregator.validate_aggregation():
            print("❌ ERROR: Data validation failed")
            return False
        print(
            f"✓ Data loaded successfully: {len(aggregated_df)} records, {len(aggregated_df.columns)} columns"
        )
    except Exception as e:
        print(f"❌ ERROR during data loading: {e}")
        return False

    print("\nInitializing analyzers...")
    try:
        root_cause_analyzer = RootCauseAnalyzer(aggregator)
        processor = NaturalLanguageQueryProcessor(
            data_aggregator=aggregator,
            root_cause_analyzer=root_cause_analyzer,
            api_key=OPENAI_API_KEY,
        )
        print("✓ System initialized successfully")
    except Exception as e:
        print(f"❌ ERROR during system initialization: {e}")
        return False

    # Step 2: Run use cases
    print_section("STEP 2: Running Example Use Cases")
    print(f"Processing {len(USE_CASES)} example use cases...\n")

    results = []
    for i, use_case in enumerate(USE_CASES, 1):
        print(f"\n{'='*80}")
        print(f"USE CASE {use_case['id']}/{len(USE_CASES)}: {use_case['description']}")
        print(f"{'='*80}")

        try:
            print(f"\nProcessing query...")
            start_time = time.time()
            result = processor.process_query(use_case["query"])
            elapsed_time = time.time() - start_time

            success = print_result(result, use_case)
            results.append(
                {
                    "use_case_id": use_case["id"],
                    "query": use_case["query"],
                    "status": "success" if success else "error",
                    "elapsed_time": round(elapsed_time, 2),
                    "has_insight": bool(result.get("insight")),
                    "has_recommendations": bool(result.get("recommendations")),
                }
            )

            if success:
                print(f"\n✓ Use case {use_case['id']} completed in {elapsed_time:.2f}s")
            else:
                print(
                    f"\n⚠ Use case {use_case['id']} completed with errors in {elapsed_time:.2f}s"
                )

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            results.append(
                {
                    "use_case_id": use_case["id"],
                    "query": use_case["query"],
                    "status": "error",
                    "error": str(e),
                }
            )

        # Small delay between queries for readability
        if i < len(USE_CASES):
            time.sleep(1)

    # Step 3: Summary
    print_section("STEP 3: Demo Summary")

    successful = [r for r in results if r["status"] == "success"]
    failed = [r for r in results if r["status"] == "error"]

    print(f"Total Use Cases: {len(USE_CASES)}")
    print(f"✅ Successful: {len(successful)}/{len(USE_CASES)}")
    print(f"❌ Failed: {len(failed)}/{len(USE_CASES)}")

    if successful:
        avg_time = sum(r.get("elapsed_time", 0) for r in successful) / len(successful)
        print(f"\nAverage Processing Time: {avg_time:.2f}s")
        print(
            f"Insights Generated: {sum(1 for r in successful if r.get('has_insight'))}/{len(successful)}"
        )
        print(
            f"Recommendations Generated: {sum(1 for r in successful if r.get('has_recommendations'))}/{len(successful)}"
        )

    if failed:
        print("\n⚠ Failed Use Cases:")
        for result in failed:
            print(
                f"  - Use Case {result['use_case_id']}: {result.get('error', 'Unknown error')}"
            )

    # Save results
    output_dir = Path("outputs/demo_results")
    output_dir.mkdir(parents=True, exist_ok=True)
    results_file = output_dir / "demo_results.json"
    with open(results_file, "w") as f:
        json.dump(
            {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_use_cases": len(USE_CASES),
                "successful": len(successful),
                "failed": len(failed),
                "results": results,
            },
            f,
            indent=2,
            default=str,
        )
    print(f"\n✓ Demo results saved to: {results_file}")

    print_header("DEMO COMPLETE")

    return len(failed) == 0


def main():
    """Main entry point."""
    try:
        success = run_demo()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠ Demo interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ FATAL ERROR: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
