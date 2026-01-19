"""
Data Filter

Dynamically filters aggregated data based on query parameters.
"""
import pandas as pd
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DataFilter:
    """
    Filters aggregated data based on query parameters.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize DataFilter.
        
        Args:
            data: Aggregated DataFrame to filter
        """
        self.data = data.copy()
        self._ensure_date_columns()
    
    def _ensure_date_columns(self):
        """Ensure date columns are datetime type."""
        date_columns = ['order_date', 'promised_delivery_date', 'actual_delivery_date']
        for col in date_columns:
            if col in self.data.columns:
                self.data[col] = pd.to_datetime(self.data[col], errors='coerce')
    
    def apply_filters(self, filters: Dict[str, Any]) -> pd.DataFrame:
        """
        Apply filters to data.
        
        Args:
            filters: Dictionary of filter parameters
            
        Returns:
            Filtered DataFrame
        """
        filtered_data = self.data.copy()
        
        # Date range filter
        if 'date_range' in filters and filters['date_range']:
            start_date, end_date = filters['date_range']
            if start_date and end_date:
                filtered_data = filtered_data[
                    (pd.to_datetime(filtered_data['order_date']) >= pd.Timestamp(start_date)) &
                    (pd.to_datetime(filtered_data['order_date']) <= pd.Timestamp(end_date))
                ]
                logger.info(f"Applied date filter: {start_date} to {end_date}")
        
        # City filter - handle both single and multiple cities
        if 'cities' in filters and filters['cities']:
            # Multiple cities (for comparison queries)
            cities_list = filters['cities']
            if isinstance(cities_list, list) and len(cities_list) > 0:
                # Filter to include any of the cities
                city_mask = pd.Series([False] * len(filtered_data))
                for city in cities_list:
                    city_mask |= filtered_data['city'].str.contains(city, case=False, na=False)
                filtered_data = filtered_data[city_mask]
                logger.info(f"Applied cities filter: {cities_list}")
        elif 'city' in filters and filters['city']:
            # Single city
            city = filters['city']
            filtered_data = filtered_data[
                filtered_data['city'].str.contains(city, case=False, na=False)
            ]
            logger.info(f"Applied city filter: {city}")
        
        # State filter
        if 'state' in filters and filters['state']:
            state = filters['state']
            filtered_data = filtered_data[
                filtered_data['state'].str.contains(state, case=False, na=False)
            ]
            logger.info(f"Applied state filter: {state}")
        
        # Warehouse filter
        if 'warehouse_id' in filters and filters['warehouse_id']:
            warehouse_id = filters['warehouse_id']
            filtered_data = filtered_data[filtered_data['warehouse_id'] == warehouse_id]
            logger.info(f"Applied warehouse filter: {warehouse_id}")
        
        # Client filter
        if 'client_id' in filters and filters['client_id']:
            client_id = filters['client_id']
            filtered_data = filtered_data[filtered_data['client_id'] == client_id]
            logger.info(f"Applied client filter: {client_id}")
        
        # Driver filter
        if 'driver_id' in filters and filters['driver_id']:
            driver_id = filters['driver_id']
            filtered_data = filtered_data[filtered_data['driver_id'] == driver_id]
            logger.info(f"Applied driver filter: {driver_id}")
        
        # Status filter
        if 'status' in filters and filters['status']:
            status = filters['status']
            if isinstance(status, list):
                filtered_data = filtered_data[filtered_data['status'].isin(status)]
            else:
                filtered_data = filtered_data[filtered_data['status'] == status]
            logger.info(f"Applied status filter: {status}")
        
        logger.info(f"Filtered data: {len(filtered_data)} records (from {len(self.data)})")
        
        return filtered_data
    
    def get_filter_summary(self, filtered_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Get summary of filtered data.
        
        Args:
            filtered_data: Filtered DataFrame
            
        Returns:
            Summary dictionary
        """
        if len(filtered_data) == 0:
            return {
                'total_records': 0,
                'message': 'No records match the filters'
            }
        
        summary = {
            'total_records': len(filtered_data),
            'date_range': {
                'start': filtered_data['order_date'].min() if 'order_date' in filtered_data.columns else None,
                'end': filtered_data['order_date'].max() if 'order_date' in filtered_data.columns else None
            },
            'status_distribution': filtered_data['status'].value_counts().to_dict() if 'status' in filtered_data.columns else {},
            'unique_entities': {
                'cities': filtered_data['city'].nunique() if 'city' in filtered_data.columns else 0,
                'warehouses': filtered_data['warehouse_id'].nunique() if 'warehouse_id' in filtered_data.columns else 0,
                'clients': filtered_data['client_id'].nunique() if 'client_id' in filtered_data.columns else 0,
                'drivers': filtered_data['driver_id'].nunique() if 'driver_id' in filtered_data.columns else 0
            }
        }
        
        return summary
