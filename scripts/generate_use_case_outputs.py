"""
Script to generate sample outputs for all 6 example use cases.
"""

import sys
import os
import json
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


def generate_outputs():
    """Generate outputs for all use cases."""
    print("=" * 80)
    print("GENERATING USE CASE OUTPUTS")
    print("=" * 80)

    # Initialize system
    print("\n[1/4] Loading and aggregating data...")
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregated_df = aggregator.aggregate_data()
    aggregator.validate_aggregation()
    print(f"✓ Data loaded: {len(aggregated_df)} records")

    print("\n[2/4] Initializing analyzers...")
    root_cause_analyzer = RootCauseAnalyzer(aggregator)
    processor = NaturalLanguageQueryProcessor(
        data_aggregator=aggregator,
        root_cause_analyzer=root_cause_analyzer,
        api_key=OPENAI_API_KEY,
    )
    print("✓ System initialized")

    # Create output directory
    output_dir = Path("outputs/use_case_results")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\n[3/4] Processing use cases...")
    results = []

    for i, use_case in enumerate(USE_CASES, 1):
        print(f"\n[{i}/6] Processing: {use_case['query']}")
        try:
            result = processor.process_query(use_case["query"])

            # Save individual result
            output_file = output_dir / f"use_case_{use_case['id']}.json"
            with open(output_file, "w") as f:
                json.dump(
                    {
                        "use_case_id": use_case["id"],
                        "description": use_case["description"],
                        "query": use_case["query"],
                        "result": result,
                    },
                    f,
                    indent=2,
                    default=str,
                )

            # Create human-readable output
            text_file = output_dir / f"use_case_{use_case['id']}.txt"
            with open(text_file, "w") as f:
                f.write("=" * 80 + "\n")
                f.write(f"USE CASE {use_case['id']}: {use_case['description']}\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"QUERY: {use_case['query']}\n\n")
                f.write("INSIGHT:\n")
                f.write("-" * 80 + "\n")
                f.write(result.get("insight", "No insight generated.") + "\n\n")
                f.write("RECOMMENDATIONS:\n")
                f.write("-" * 80 + "\n")
                for j, rec in enumerate(result.get("recommendations", []), 1):
                    f.write(f"{j}. {rec}\n")
                f.write("\n" + "=" * 80 + "\n")

            results.append(
                {
                    "use_case_id": use_case["id"],
                    "query": use_case["query"],
                    "status": "success",
                    "output_file": str(output_file),
                    "text_file": str(text_file),
                }
            )
            print(f"  ✓ Saved to {output_file}")

        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append(
                {
                    "use_case_id": use_case["id"],
                    "query": use_case["query"],
                    "status": "error",
                    "error": str(e),
                }
            )

    # Save summary
    summary_file = output_dir / "summary.json"
    with open(summary_file, "w") as f:
        json.dump(
            {
                "total_use_cases": len(USE_CASES),
                "successful": len([r for r in results if r["status"] == "success"]),
                "failed": len([r for r in results if r["status"] == "error"]),
                "results": results,
            },
            f,
            indent=2,
            default=str,
        )

    print("\n[4/4] Summary saved")
    print(
        f"\n✓ Generated {len([r for r in results if r['status'] == 'success'])}/{len(USE_CASES)} use case outputs"
    )
    print(f"✓ Outputs saved to: {output_dir}")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    generate_outputs()
