"""
Test suite for data_loader module.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataAggregator
import pandas as pd


def test_data_loading():
    """Test that all data files can be loaded."""
    aggregator = DataAggregator()
    result = aggregator.load_all_data()
    assert result, "Data loading should succeed"
    assert len(aggregator.raw_data) == 8, "Should load 8 CSV files"
    print("✓ Data loading test passed")


def test_data_aggregation():
    """Test data aggregation."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    assert df is not None, "Aggregated data should not be None"
    assert len(df) > 0, "Aggregated data should have records"
    assert 'order_id' in df.columns, "order_id should be present"
    print("✓ Data aggregation test passed")


def test_joins():
    """Test that all joins are performed correctly."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    df = aggregator.aggregate_data()
    
    # Check warehouse_logs join
    assert 'warehouse_id' in df.columns, "warehouse_id from warehouse_logs should be present"
    assert 'picking_start' in df.columns or 'picking_start_warehouse' in df.columns, "warehouse_logs columns should be present"
    
    # Check fleet_logs join
    assert 'driver_id' in df.columns, "driver_id from fleet_logs should be present"
    
    # Check feedback join
    assert 'feedback_text' in df.columns or 'sentiment' in df.columns, "feedback columns should be present"
    
    # Check external_factors join
    assert 'traffic_condition' in df.columns or 'weather_condition' in df.columns, "external_factors columns should be present"
    
    # Check clients join
    assert 'client_name' in df.columns or 'client_name_client' in df.columns, "clients columns should be present"
    
    # Check warehouses join
    assert 'warehouse_name' in df.columns or 'warehouse_name_warehouse_info' in df.columns, "warehouses columns should be present"
    
    # Check drivers join
    assert 'driver_name' in df.columns or 'driver_name_driver' in df.columns, "drivers columns should be present"
    
    print("✓ Joins test passed")


def test_validation():
    """Test data validation."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    result = aggregator.validate_aggregation()
    assert result, "Validation should pass"
    print("✓ Validation test passed")


def test_data_summary():
    """Test data summary generation."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    summary = aggregator.get_data_summary()
    
    assert 'total_records' in summary, "Summary should have total_records"
    assert 'total_columns' in summary, "Summary should have total_columns"
    assert summary['total_records'] > 0, "Should have records"
    print("✓ Data summary test passed")


def test_export():
    """Test data export."""
    aggregator = DataAggregator()
    aggregator.load_all_data()
    aggregator.aggregate_data()
    
    output_path = aggregator.export_aggregated_data(format='csv')
    assert output_path.exists(), "Exported file should exist"
    print("✓ Export test passed")


def run_all_tests():
    """Run all tests."""
    print("="*60)
    print("RUNNING DATA LOADER TESTS")
    print("="*60)
    
    try:
        test_data_loading()
        test_data_aggregation()
        test_joins()
        test_validation()
        test_data_summary()
        test_export()
        
        print("="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)
        return True
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
