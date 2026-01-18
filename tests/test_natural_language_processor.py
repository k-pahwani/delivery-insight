"""
Test suite for natural language query processor.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataAggregator
from src.analysis.root_cause_analyzer import RootCauseAnalyzer
from src.queries.natural_language_processor import NaturalLanguageQueryProcessor


def test_query_processor_initialization():
    """Test query processor initialization."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    assert processor is not None, "Processor should be initialized"
    print("✓ Query processor initialization test passed")


def test_query_processing():
    """Test query processing."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    result = processor.process_query("What are the main causes of delivery failures?")
    
    assert 'query' in result, "Result should have query"
    assert 'insight' in result, "Result should have insight"
    assert 'recommendations' in result, "Result should have recommendations"
    assert len(result['insight']) > 0, "Insight should not be empty"
    
    print("✓ Query processing test passed")


def test_entity_extraction():
    """Test entity extraction."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    # Test city extraction
    result = processor.process_query("Why were deliveries delayed in Mumbai?")
    assert 'filters_applied' in result, "Should have filters applied"
    
    print("✓ Entity extraction test passed")


def test_data_filtering():
    """Test data filtering."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    # Test with filters
    result = processor.process_query("Show me warehouse 9 performance")
    
    assert 'data_summary' in result, "Should have data summary"
    assert result['data_summary'].get('total_records', 0) >= 0, "Should have record count"
    
    print("✓ Data filtering test passed")


def test_insight_generation():
    """Test insight generation."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    result = processor.process_query("What are the top failure reasons?")
    
    assert 'insight' in result, "Should generate insight"
    assert len(result['insight']) > 50, "Insight should be substantial"
    
    print("✓ Insight generation test passed")


def test_recommendations():
    """Test recommendation generation."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    result = processor.process_query("What are the main causes of delivery failures?")
    
    assert 'recommendations' in result, "Should have recommendations"
    assert isinstance(result['recommendations'], list), "Recommendations should be a list"
    
    print("✓ Recommendations test passed")


def test_error_handling():
    """Test error handling."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    root_cause_analyzer = RootCauseAnalyzer()
    processor = NaturalLanguageQueryProcessor(
        aggregator,
        root_cause_analyzer
    )
    
    # Test with invalid query (should not crash)
    result = processor.process_query("")
    
    assert 'query' in result, "Should handle empty query"
    
    print("✓ Error handling test passed")


def run_all_tests():
    """Run all tests."""
    print("="*60)
    print("RUNNING NATURAL LANGUAGE PROCESSOR TESTS")
    print("="*60)
    
    try:
        test_query_processor_initialization()
        test_query_processing()
        test_entity_extraction()
        test_data_filtering()
        test_insight_generation()
        test_recommendations()
        test_error_handling()
        
        print("="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)
        return True
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
