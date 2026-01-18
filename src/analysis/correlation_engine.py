"""
Correlation Engine

Correlates delivery failures with various patterns and external factors.
"""
import pandas as pd
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

from src.utils.text_processor import TextProcessor

logger = logging.getLogger(__name__)


class CorrelationEngine:
    """
    Correlates events and patterns with delivery failures.
    """
    
    def __init__(self, text_processor: TextProcessor):
        """
        Initialize the CorrelationEngine.
        
        Args:
            text_processor: TextProcessor instance for text analysis
        """
        self.text_processor = text_processor
    
    def correlate_traffic_with_delays(
        self, 
        data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Correlate traffic conditions with delivery delays.
        
        Args:
            data: Aggregated data DataFrame
            
        Returns:
            Dictionary with correlation results
        """
        logger.info("Correlating traffic conditions with delays")
        
        # Filter delivered orders with actual delivery dates
        delivered = data[
            (data['status'] == 'Delivered') & 
            (data['actual_delivery_date'].notna()) &
            (data['promised_delivery_date'].notna())
        ].copy()
        
        if len(delivered) == 0:
            return {'correlation': None, 'message': 'No delivered orders with dates'}
        
        # Calculate delays
        delivered['delay_hours'] = (
            pd.to_datetime(delivered['actual_delivery_date']) - 
            pd.to_datetime(delivered['promised_delivery_date'])
        ).dt.total_seconds() / 3600
        
        # Group by traffic condition
        traffic_analysis = delivered.groupby('traffic_condition').agg({
            'delay_hours': 'mean',
            'order_id': 'count'
        }).reset_index()
        
        traffic_analysis.columns = ['traffic_condition', 'avg_delay_hours', 'total_orders']
        
        # Calculate correlation
        correlation_data = {
            'by_traffic': traffic_analysis.to_dict('records'),
            'summary': {
                'heavy_traffic_avg_delay': delivered[
                    delivered['traffic_condition'] == 'Heavy'
                ]['delay_hours'].mean() if 'Heavy' in delivered['traffic_condition'].values else None,
                'moderate_traffic_avg_delay': delivered[
                    delivered['traffic_condition'] == 'Moderate'
                ]['delay_hours'].mean() if 'Moderate' in delivered['traffic_condition'].values else None,
                'clear_traffic_avg_delay': delivered[
                    delivered['traffic_condition'] == 'Clear'
                ]['delay_hours'].mean() if 'Clear' in delivered['traffic_condition'].values else None,
            }
        }
        
        logger.info(f"Traffic correlation analysis complete: {len(traffic_analysis)} traffic conditions")
        return correlation_data
    
    def correlate_stockouts_with_cancellations(
        self, 
        data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Correlate stockouts with order cancellations/failures.
        
        Args:
            data: Aggregated data DataFrame
            
        Returns:
            Dictionary with correlation results
        """
        logger.info("Correlating stockouts with cancellations")
        
        # Extract stockout indicators from notes
        data['has_stockout'] = data['notes'].apply(
            lambda x: 'stock' in str(x).lower() if pd.notna(x) else False
        ) | data['failure_reason'].apply(
            lambda x: 'stockout' in str(x).lower() if pd.notna(x) else False
        )
        
        # Analyze correlation
        stockout_analysis = data.groupby('has_stockout').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count'
        }).reset_index()
        
        stockout_analysis.columns = ['has_stockout', 'failed_count', 'total_orders']
        stockout_analysis['failure_rate'] = (
            stockout_analysis['failed_count'] / stockout_analysis['total_orders'] * 100
        )
        
        correlation_data = {
            'by_stockout': stockout_analysis.to_dict('records'),
            'summary': {
                'stockout_failure_rate': stockout_analysis[
                    stockout_analysis['has_stockout'] == True
                ]['failure_rate'].iloc[0] if True in stockout_analysis['has_stockout'].values else None,
                'no_stockout_failure_rate': stockout_analysis[
                    stockout_analysis['has_stockout'] == False
                ]['failure_rate'].iloc[0] if False in stockout_analysis['has_stockout'].values else None,
            }
        }
        
        logger.info("Stockout correlation analysis complete")
        return correlation_data
    
    def correlate_weather_with_delays(
        self, 
        data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Correlate weather conditions with delivery delays.
        
        Args:
            data: Aggregated data DataFrame
            
        Returns:
            Dictionary with correlation results
        """
        logger.info("Correlating weather conditions with delays")
        
        delivered = data[
            (data['status'] == 'Delivered') & 
            (data['actual_delivery_date'].notna()) &
            (data['promised_delivery_date'].notna())
        ].copy()
        
        if len(delivered) == 0:
            return {'correlation': None, 'message': 'No delivered orders with dates'}
        
        delivered['delay_hours'] = (
            pd.to_datetime(delivered['actual_delivery_date']) - 
            pd.to_datetime(delivered['promised_delivery_date'])
        ).dt.total_seconds() / 3600
        
        weather_analysis = delivered.groupby('weather_condition').agg({
            'delay_hours': 'mean',
            'order_id': 'count'
        }).reset_index()
        
        weather_analysis.columns = ['weather_condition', 'avg_delay_hours', 'total_orders']
        
        correlation_data = {
            'by_weather': weather_analysis.to_dict('records'),
            'summary': {
                'rain_avg_delay': delivered[
                    delivered['weather_condition'] == 'Rain'
                ]['delay_hours'].mean() if 'Rain' in delivered['weather_condition'].values else None,
                'fog_avg_delay': delivered[
                    delivered['weather_condition'] == 'Fog'
                ]['delay_hours'].mean() if 'Fog' in delivered['weather_condition'].values else None,
                'clear_avg_delay': delivered[
                    delivered['weather_condition'] == 'Clear'
                ]['delay_hours'].mean() if 'Clear' in delivered['weather_condition'].values else None,
            }
        }
        
        logger.info(f"Weather correlation analysis complete: {len(weather_analysis)} weather conditions")
        return correlation_data
    
    def correlate_warehouse_with_failures(
        self, 
        data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Correlate warehouse-specific issues with failures.
        
        Args:
            data: Aggregated data DataFrame
            
        Returns:
            Dictionary with correlation results
        """
        logger.info("Correlating warehouse issues with failures")
        
        # Extract warehouse issues from notes
        data['warehouse_issues'] = data['notes'].apply(
            lambda x: self.text_processor.extract_from_warehouse_notes(x) if pd.notna(x) else []
        )
        
        # Analyze by warehouse
        warehouse_analysis = data.groupby('warehouse_id').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count',
            'warehouse_issues': lambda x: [item for sublist in x if isinstance(sublist, list) for item in sublist]
        }).reset_index()
        
        warehouse_analysis.columns = ['warehouse_id', 'failed_count', 'total_orders', 'all_issues']
        warehouse_analysis['failure_rate'] = (
            warehouse_analysis['failed_count'] / warehouse_analysis['total_orders'] * 100
        )
        
        # Get top issues per warehouse
        warehouse_analysis['top_issues'] = warehouse_analysis['all_issues'].apply(
            lambda x: dict(Counter(x).most_common(3)) if isinstance(x, list) else {}
        )
        
        correlation_data = {
            'by_warehouse': warehouse_analysis[['warehouse_id', 'failed_count', 'total_orders', 'failure_rate', 'top_issues']].to_dict('records'),
            'top_failing_warehouses': warehouse_analysis.nlargest(10, 'failure_rate')[
                ['warehouse_id', 'failure_rate', 'failed_count']
            ].to_dict('records')
        }
        
        logger.info(f"Warehouse correlation analysis complete: {len(warehouse_analysis)} warehouses")
        return correlation_data
    
    def correlate_time_patterns(
        self, 
        data: pd.DataFrame
    ) -> Dict[str, any]:
        """
        Correlate time-based patterns with failures.
        
        Args:
            data: Aggregated data DataFrame
            
        Returns:
            Dictionary with correlation results
        """
        logger.info("Analyzing time-based patterns")
        
        data['order_date'] = pd.to_datetime(data['order_date'])
        data['hour'] = data['order_date'].dt.hour
        data['day_of_week'] = data['order_date'].dt.day_name()
        data['month'] = data['order_date'].dt.month
        
        # Analyze by hour
        hourly_analysis = data.groupby('hour').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count'
        }).reset_index()
        hourly_analysis.columns = ['hour', 'failed_count', 'total_orders']
        hourly_analysis['failure_rate'] = (
            hourly_analysis['failed_count'] / hourly_analysis['total_orders'] * 100
        )
        
        # Analyze by day of week
        daily_analysis = data.groupby('day_of_week').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count'
        }).reset_index()
        daily_analysis.columns = ['day_of_week', 'failed_count', 'total_orders']
        daily_analysis['failure_rate'] = (
            daily_analysis['failed_count'] / daily_analysis['total_orders'] * 100
        )
        
        correlation_data = {
            'by_hour': hourly_analysis.to_dict('records'),
            'by_day_of_week': daily_analysis.to_dict('records'),
            'peak_failure_hours': hourly_analysis.nlargest(5, 'failure_rate')[
                ['hour', 'failure_rate']
            ].to_dict('records'),
            'peak_failure_days': daily_analysis.nlargest(5, 'failure_rate')[
                ['day_of_week', 'failure_rate']
            ].to_dict('records')
        }
        
        logger.info("Time pattern analysis complete")
        return correlation_data


# Fix imports
from collections import Counter
