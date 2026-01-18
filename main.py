"""
Main Entry Point for Delivery Failure Analysis System

Accepts natural language queries and returns insights.
"""
import sys
import os
import json
import logging
from pathlib import Path

from src.data_loader import DataAggregator
from src.analysis.root_cause_analyzer import RootCauseAnalyzer
from src.queries.natural_language_processor import NaturalLanguageQueryProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_api_key() -> str:
    """Load OpenAI API key from environment variable."""
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable not set. "
            "Please set it before running: export OPENAI_API_KEY='your-api-key'"
        )
    
    return api_key


def save_result(result: dict, query: str, output_dir: Path = Path("outputs")):
    """Save query result to file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create safe filename from query
    safe_query = "".join(c for c in query[:50] if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_query = safe_query.replace(' ', '_')
    
    output_file = output_dir / f"query_result_{safe_query}.json"
    
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2, default=str)
    
    logger.info(f"Result saved to {output_file}")


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python main.py '<your question>'")
        print("\nExamples:")
        print('  python main.py "Why were deliveries delayed in Mumbai yesterday?"')
        print('  python main.py "What are the main causes of delivery failures?"')
        print('  python main.py "Compare delivery performance between Mumbai and Delhi"')
        print('  python main.py "Show me warehouse 9 performance in August"')
        return
    
    # Load and aggregate data
    logger.info("Initializing system...")
    aggregator = DataAggregator()
    
    if not aggregator.load_all_data():
        print("ERROR: Failed to load data files")
        return
    
    aggregated_df = aggregator.aggregate_data()
    
    if not aggregator.validate_aggregation():
        print("ERROR: Data validation failed")
        return
    
    # Initialize analyzers
    root_cause_analyzer = RootCauseAnalyzer()
    
    # Load API key
    api_key = load_api_key()
    
    # Initialize query processor
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer,
        api_key=api_key
    )
    
    # Process query
    query = " ".join(sys.argv[1:])
    print(f"\n{'='*60}")
    print(f"QUERY: {query}")
    print(f"{'='*60}\n")
    
    result = processor.process_query(query)
    
    # Display results
    if 'error' in result:
        print(f"ERROR: {result['error']}\n")
        print(result['insight'])
    else:
        print("INSIGHT:")
        print("-" * 60)
        print(result['insight'])
        print("\n" + "-" * 60)
        
        if result.get('recommendations'):
            print("\nRECOMMENDATIONS:")
            print("-" * 60)
            for i, rec in enumerate(result['recommendations'], 1):
                print(f"{i}. {rec}")
            print("-" * 60)
        
        if result.get('data_summary'):
            summary = result['data_summary']
            print(f"\nDATA SUMMARY:")
            print(f"  Total records analyzed: {summary.get('total_records', 0)}")
            if 'status_distribution' in summary:
                print(f"  Status distribution: {summary['status_distribution']}")
    
    print(f"\n{'='*60}\n")
    
    # Save results
    save_result(result, query)
    print(f"Results saved to outputs/query_result_*.json")


if __name__ == "__main__":
    main()
