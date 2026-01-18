"""
Test suite for root cause analyzer module.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataAggregator
from src.analysis.root_cause_analyzer import RootCauseAnalyzer
from src.utils.text_processor import TextProcessor
from src.analysis.correlation_engine import CorrelationEngine


def test_text_processor():
    """Test text processor."""
    processor = TextProcessor()
    
    # Test warehouse notes
    warehouse_note = "Stock delay on item"
    reasons = processor.extract_from_warehouse_notes(warehouse_note)
    assert len(reasons) > 0, "Should extract warehouse reasons"
    
    # Test fleet notes
    fleet_note = "Address not found"
    reasons = processor.extract_from_fleet_notes(fleet_note)
    assert len(reasons) > 0, "Should extract fleet reasons"
    
    # Test categorization
    category = processor.categorize_failure_reason("Stockout")
    assert category == "Warehouse", "Should categorize as Warehouse"
    
    print("✓ Text processor test passed")


def test_correlation_engine():
    """Test correlation engine."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    text_processor = TextProcessor()
    correlation_engine = CorrelationEngine(text_processor)
    
    # Test traffic correlation
    traffic_corr = correlation_engine.correlate_traffic_with_delays(df)
    assert 'by_traffic' in traffic_corr, "Should have traffic correlation data"
    
    # Test stockout correlation
    stockout_corr = correlation_engine.correlate_stockouts_with_cancellations(df)
    assert 'by_stockout' in stockout_corr, "Should have stockout correlation data"
    
    print("✓ Correlation engine test passed")


def test_root_cause_analyzer():
    """Test root cause analyzer."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    analyzer = RootCauseAnalyzer()
    results = analyzer.analyze(df)
    
    # Check structure
    assert 'summary' in results, "Should have summary"
    assert 'failure_reasons' in results, "Should have failure reasons"
    assert 'categorized_causes' in results, "Should have categorized causes"
    assert 'correlations' in results, "Should have correlations"
    assert 'patterns' in results, "Should have patterns"
    assert 'top_issues' in results, "Should have top issues"
    
    # Check summary
    assert 'failure_rate' in results['summary'], "Summary should have failure_rate"
    assert results['summary']['total_orders'] > 0, "Should have orders"
    
    # Check categories
    assert len(results['categorized_causes']['categories']) > 0, "Should have categories"
    
    print("✓ Root cause analyzer test passed")


def test_failure_reason_extraction():
    """Test failure reason extraction from multiple sources."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    analyzer = RootCauseAnalyzer()
    results = analyzer.analyze(df)
    
    failure_reasons = results['failure_reasons']
    
    # Should extract from multiple sources
    assert 'from_orders' in failure_reasons, "Should extract from orders"
    assert 'from_warehouse_notes' in failure_reasons, "Should extract from warehouse notes"
    assert 'from_fleet_notes' in failure_reasons, "Should extract from fleet notes"
    assert 'from_external_factors' in failure_reasons, "Should extract from external factors"
    
    print("✓ Failure reason extraction test passed")


def test_correlation_requirements():
    """Test that correlations meet requirements."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    analyzer = RootCauseAnalyzer()
    results = analyzer.analyze(df)
    
    correlations = results['correlations']
    
    # Check required correlations
    assert 'traffic_delays' in correlations, "Should correlate traffic with delays"
    assert 'stockout_cancellations' in correlations, "Should correlate stockouts with cancellations"
    assert 'warehouse_failures' in correlations, "Should correlate warehouse with failures"
    assert 'time_patterns' in correlations, "Should identify time patterns"
    
    print("✓ Correlation requirements test passed")


def test_pattern_identification():
    """Test pattern identification."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    analyzer = RootCauseAnalyzer()
    results = analyzer.analyze(df)
    
    patterns = results['patterns']
    
    # Check pattern identification
    assert 'warehouse_bottlenecks' in patterns, "Should identify warehouse bottlenecks"
    assert 'driver_performance' in patterns, "Should analyze driver performance"
    assert 'time_based_patterns' in patterns, "Should identify time-based patterns"
    
    print("✓ Pattern identification test passed")


def run_all_tests():
    """Run all tests."""
    print("="*60)
    print("RUNNING ROOT CAUSE ANALYZER TESTS")
    print("="*60)
    
    try:
        test_text_processor()
        test_correlation_engine()
        test_root_cause_analyzer()
        test_failure_reason_extraction()
        test_correlation_requirements()
        test_pattern_identification()
        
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
