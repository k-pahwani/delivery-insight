"""
Data Aggregation and Integration Module

This module loads and aggregates multi-domain data from CSV files into a unified dataset.
"""
import pandas as pd
import logging
from typing import Dict, Optional
from pathlib import Path
from datetime import datetime

from config.data_paths import CSV_FILES, validate_data_files

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataAggregator:
    """
    Aggregates multi-domain data from CSV files into a unified dataset.
    """
    
    def __init__(self):
        """Initialize the DataAggregator."""
        self.raw_data: Dict[str, pd.DataFrame] = {}
        self.aggregated_data: Optional[pd.DataFrame] = None
        self._load_timestamp: Optional[datetime] = None
    
    def load_all_data(self) -> bool:
        """
        Load all CSV files into memory.
        
        Returns:
            bool: True if all files loaded successfully, False otherwise
        """
        logger.info("Starting data loading process...")
        
        # Validate files exist
        if not validate_data_files():
            logger.error("Data file validation failed")
            return False
        
        try:
            # Load all CSV files
            for name, file_path in CSV_FILES.items():
                logger.info(f"Loading {name} from {file_path}")
                self.raw_data[name] = pd.read_csv(file_path)
                logger.info(f"Loaded {name}: {len(self.raw_data[name])} records")
            
            self._load_timestamp = datetime.now()
            logger.info("All data files loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading data files: {str(e)}")
            raise
    
    def aggregate_data(self) -> pd.DataFrame:
        """
        Aggregate all data sources into a unified DataFrame.
        
        Returns:
            pd.DataFrame: Unified dataset with all order-related information
        """
        if not self.raw_data:
            raise ValueError("No data loaded. Call load_all_data() first.")
        
        logger.info("Starting data aggregation...")
        
        # Start with orders as the base table
        orders_df = self.raw_data["orders"].copy()
        logger.info(f"Base orders table: {len(orders_df)} records")
        
        # Convert date columns to datetime
        date_columns = ['order_date', 'promised_delivery_date', 'actual_delivery_date', 'created_at']
        for col in date_columns:
            if col in orders_df.columns:
                orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')
        
        # Join warehouse_logs on order_id
        if "warehouse_logs" in self.raw_data:
            warehouse_logs = self.raw_data["warehouse_logs"].copy()
            # Convert date columns
            warehouse_date_cols = ['picking_start', 'picking_end', 'dispatch_time']
            for col in warehouse_date_cols:
                if col in warehouse_logs.columns:
                    warehouse_logs[col] = pd.to_datetime(warehouse_logs[col], errors='coerce')
            
            # Merge warehouse logs (left join to keep all orders)
            orders_df = orders_df.merge(
                warehouse_logs,
                on='order_id',
                how='left',
                suffixes=('', '_warehouse')
            )
            logger.info(f"After warehouse_logs join: {len(orders_df)} records")
        
        # Join fleet_logs on order_id
        if "fleet_logs" in self.raw_data:
            fleet_logs = self.raw_data["fleet_logs"].copy()
            # Convert date columns
            fleet_date_cols = ['departure_time', 'arrival_time', 'created_at']
            for col in fleet_date_cols:
                if col in fleet_logs.columns:
                    fleet_logs[col] = pd.to_datetime(fleet_logs[col], errors='coerce')
            
            # Merge fleet logs (left join)
            orders_df = orders_df.merge(
                fleet_logs,
                on='order_id',
                how='left',
                suffixes=('', '_fleet')
            )
            logger.info(f"After fleet_logs join: {len(orders_df)} records")
        
        # Join feedback on order_id
        if "feedback" in self.raw_data:
            feedback = self.raw_data["feedback"].copy()
            # Convert date columns
            if 'created_at' in feedback.columns:
                feedback['created_at'] = pd.to_datetime(feedback['created_at'], errors='coerce')
            
            # Merge feedback (left join)
            orders_df = orders_df.merge(
                feedback,
                on='order_id',
                how='left',
                suffixes=('', '_feedback')
            )
            logger.info(f"After feedback join: {len(orders_df)} records")
        
        # Join external_factors on order_id
        if "external_factors" in self.raw_data:
            external_factors = self.raw_data["external_factors"].copy()
            # Convert date columns
            if 'recorded_at' in external_factors.columns:
                external_factors['recorded_at'] = pd.to_datetime(external_factors['recorded_at'], errors='coerce')
            
            # Merge external factors (left join)
            orders_df = orders_df.merge(
                external_factors,
                on='order_id',
                how='left',
                suffixes=('', '_external')
            )
            logger.info(f"After external_factors join: {len(orders_df)} records")
        
        # Link clients (orders → clients)
        if "clients" in self.raw_data:
            clients = self.raw_data["clients"].copy()
            orders_df = orders_df.merge(
                clients,
                on='client_id',
                how='left',
                suffixes=('', '_client')
            )
            logger.info(f"After clients join: {len(orders_df)} records")
        
        # Link warehouses (warehouse_logs → warehouses)
        if "warehouses" in self.raw_data and "warehouse_id" in orders_df.columns:
            warehouses = self.raw_data["warehouses"].copy()
            orders_df = orders_df.merge(
                warehouses,
                on='warehouse_id',
                how='left',
                suffixes=('', '_warehouse_info')
            )
            logger.info(f"After warehouses join: {len(orders_df)} records")
        
        # Link drivers (fleet_logs → drivers)
        if "drivers" in self.raw_data and "driver_id" in orders_df.columns:
            drivers = self.raw_data["drivers"].copy()
            orders_df = orders_df.merge(
                drivers,
                on='driver_id',
                how='left',
                suffixes=('', '_driver')
            )
            logger.info(f"After drivers join: {len(orders_df)} records")
        
        # Store aggregated data
        self.aggregated_data = orders_df
        
        logger.info(f"Aggregation complete: {len(orders_df)} records, {len(orders_df.columns)} columns")
        
        return orders_df
    
    def get_aggregated_data(self) -> pd.DataFrame:
        """
        Get the aggregated dataset.
        
        Returns:
            pd.DataFrame: Unified dataset
            
        Raises:
            ValueError: If data has not been aggregated yet
        """
        if self.aggregated_data is None:
            raise ValueError("Data not aggregated. Call aggregate_data() first.")
        return self.aggregated_data.copy()
    
    def get_data_summary(self) -> Dict:
        """
        Get summary statistics of the aggregated data.
        
        Returns:
            dict: Summary statistics
        """
        if self.aggregated_data is None:
            raise ValueError("Data not aggregated. Call aggregate_data() first.")
        
        df = self.aggregated_data
        
        summary = {
            "total_records": len(df),
            "total_columns": len(df.columns),
            "order_id_unique": df['order_id'].nunique() if 'order_id' in df.columns else 0,
            "date_range": {
                "earliest": df['order_date'].min() if 'order_date' in df.columns else None,
                "latest": df['order_date'].max() if 'order_date' in df.columns else None,
            },
            "missing_values": df.isnull().sum().to_dict(),
            "data_types": df.dtypes.to_dict(),
            "load_timestamp": self._load_timestamp.isoformat() if self._load_timestamp else None
        }
        
        return summary
    
    def validate_aggregation(self) -> bool:
        """
        Validate the aggregated data.
        
        Returns:
            bool: True if validation passes, False otherwise
        """
        if self.aggregated_data is None:
            logger.error("No aggregated data to validate")
            return False
        
        df = self.aggregated_data
        validation_passed = True
        
        # Check 1: order_id should be present
        if 'order_id' not in df.columns:
            logger.error("Validation failed: order_id column missing")
            validation_passed = False
        
        # Check 2: Should have records
        if len(df) == 0:
            logger.error("Validation failed: No records in aggregated data")
            validation_passed = False
        
        # Check 3: order_id should be unique (one row per order)
        if df['order_id'].duplicated().any():
            duplicates = df[df['order_id'].duplicated(keep=False)]['order_id'].unique()
            logger.warning(f"Found {len(duplicates)} duplicate order_ids (expected for multiple logs per order)")
            # This is acceptable as one order can have multiple logs
        
        # Check 4: Required columns from base orders table
        required_columns = ['order_id', 'client_id', 'status']
        missing_required = [col for col in required_columns if col not in df.columns]
        if missing_required:
            logger.error(f"Validation failed: Missing required columns: {missing_required}")
            validation_passed = False
        
        if validation_passed:
            logger.info("Data validation passed")
        else:
            logger.error("Data validation failed")
        
        return validation_passed
    
    def export_aggregated_data(self, output_path: Optional[Path] = None, format: str = 'csv') -> Path:
        """
        Export aggregated data to file.
        
        Args:
            output_path: Path to output file. If None, uses default path.
            format: Export format ('csv' or 'parquet')
            
        Returns:
            Path: Path to exported file
        """
        if self.aggregated_data is None:
            raise ValueError("No aggregated data to export. Call aggregate_data() first.")
        
        if output_path is None:
            output_path = Path("outputs") / f"aggregated_data.{format}"
            output_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Exporting aggregated data to {output_path}")
        
        if format == 'csv':
            self.aggregated_data.to_csv(output_path, index=False)
        elif format == 'parquet':
            self.aggregated_data.to_parquet(output_path, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Data exported successfully: {output_path}")
        return output_path


def main():
    """Main function for testing the data aggregator."""
    aggregator = DataAggregator()
    
    # Load data
    if not aggregator.load_all_data():
        print("Failed to load data files")
        return
    
    # Aggregate data
    aggregated_df = aggregator.aggregate_data()
    
    # Validate
    if not aggregator.validate_aggregation():
        print("Data validation failed")
        return
    
    # Print summary
    summary = aggregator.get_data_summary()
    print("\n" + "="*60)
    print("DATA AGGREGATION SUMMARY")
    print("="*60)
    print(f"Total Records: {summary['total_records']}")
    print(f"Total Columns: {summary['total_columns']}")
    print(f"Unique Orders: {summary['order_id_unique']}")
    print(f"Date Range: {summary['date_range']['earliest']} to {summary['date_range']['latest']}")
    print("="*60)
    
    # Export
    output_path = aggregator.export_aggregated_data()
    print(f"\nAggregated data exported to: {output_path}")


if __name__ == "__main__":
    main()
