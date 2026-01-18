"""
Root Cause Analyzer

Identifies and categorizes root causes of delivery failures.
"""
import pandas as pd
import logging
from typing import Dict, List, Optional, Any
from collections import Counter

from src.utils.text_processor import TextProcessor
from src.analysis.correlation_engine import CorrelationEngine

logger = logging.getLogger(__name__)


class RootCauseAnalyzer:
    """
    Analyzes root causes of delivery failures from multiple data sources.
    """
    
    def __init__(self, data_aggregator=None):
        """
        Initialize the RootCauseAnalyzer.
        
        Args:
            data_aggregator: DataAggregator instance (optional)
        """
        self.text_processor = TextProcessor()
        self.correlation_engine = CorrelationEngine(self.text_processor)
        self.data_aggregator = data_aggregator
        self.analysis_results: Optional[Dict] = None
    
    def analyze(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Perform comprehensive root cause analysis.
        
        Args:
            data: Aggregated DataFrame from DataAggregator
            
        Returns:
            Dictionary with root cause analysis results
        """
        logger.info("Starting root cause analysis")
        
        if data is None or len(data) == 0:
            logger.error("No data provided for analysis")
            return {'error': 'No data provided'}
        
        results = {
            'summary': self._generate_summary(data),
            'failure_reasons': self._extract_failure_reasons(data),
            'categorized_causes': self._categorize_causes(data),
            'correlations': self._run_correlations(data),
            'patterns': self._identify_patterns(data),
            'top_issues': self._get_top_issues(data)
        }
        
        self.analysis_results = results
        logger.info("Root cause analysis complete")
        
        return results
    
    def _generate_summary(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Generate summary statistics."""
        total_orders = len(data)
        failed_orders = len(data[data['status'] == 'Failed'])
        returned_orders = len(data[data['status'] == 'Returned'])
        delivered_orders = len(data[data['status'] == 'Delivered'])
        
        return {
            'total_orders': total_orders,
            'failed_orders': failed_orders,
            'returned_orders': returned_orders,
            'delivered_orders': delivered_orders,
            'failure_rate': (failed_orders / total_orders * 100) if total_orders > 0 else 0,
            'return_rate': (returned_orders / total_orders * 100) if total_orders > 0 else 0,
            'success_rate': (delivered_orders / total_orders * 100) if total_orders > 0 else 0
        }
    
    def _extract_failure_reasons(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Extract failure reasons from all sources."""
        logger.info("Extracting failure reasons from multiple sources")
        
        # From order failure_reason field
        order_failure_reasons = data[data['failure_reason'].notna()]['failure_reason'].value_counts().to_dict()
        
        # From warehouse notes
        warehouse_notes = data[data['notes'].notna()]['notes']
        warehouse_reasons = []
        for note in warehouse_notes:
            reasons = self.text_processor.extract_from_warehouse_notes(note)
            warehouse_reasons.extend(reasons)
        warehouse_reason_counts = dict(Counter(warehouse_reasons))
        
        # From fleet notes
        fleet_notes = data[data['gps_delay_notes'].notna()]['gps_delay_notes']
        fleet_reasons = []
        for note in fleet_notes:
            reasons = self.text_processor.extract_from_fleet_notes(note)
            fleet_reasons.extend(reasons)
        fleet_reason_counts = dict(Counter(fleet_reasons))
        
        # From external factors
        external_reasons = {}
        if 'traffic_condition' in data.columns:
            traffic_counts = data['traffic_condition'].value_counts().to_dict()
            external_reasons['traffic'] = traffic_counts
        
        if 'weather_condition' in data.columns:
            weather_counts = data['weather_condition'].value_counts().to_dict()
            external_reasons['weather'] = weather_counts
        
        if 'event_type' in data.columns:
            event_counts = data[data['event_type'].notna()]['event_type'].value_counts().to_dict()
            external_reasons['events'] = event_counts
        
        return {
            'from_orders': order_failure_reasons,
            'from_warehouse_notes': warehouse_reason_counts,
            'from_fleet_notes': fleet_reason_counts,
            'from_external_factors': external_reasons
        }
    
    def _categorize_causes(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Categorize root causes into high-level categories."""
        logger.info("Categorizing root causes")
        
        # Get all failure reasons
        failure_data = data[data['status'].isin(['Failed', 'Returned'])]
        
        categories = {
            'Warehouse': [],
            'Fleet': [],
            'External': [],
            'Customer': [],
            'Unknown': []
        }
        
        # Categorize from failure_reason field
        for reason in failure_data['failure_reason'].dropna().unique():
            category = self.text_processor.categorize_failure_reason(reason)
            categories[category].append(reason)
        
        # Categorize from warehouse notes
        warehouse_notes = failure_data[failure_data['notes'].notna()]['notes']
        for note in warehouse_notes:
            reasons = self.text_processor.extract_from_warehouse_notes(note)
            for reason in reasons:
                if reason.startswith('warehouse_'):
                    categories['Warehouse'].append(reason)
        
        # Categorize from fleet notes
        fleet_notes = failure_data[failure_data['gps_delay_notes'].notna()]['gps_delay_notes']
        for note in fleet_notes:
            reasons = self.text_processor.extract_from_fleet_notes(note)
            for reason in reasons:
                if reason.startswith('fleet_'):
                    categories['Fleet'].append(reason)
        
        # Count occurrences
        category_counts = {cat: len(reasons) for cat, reasons in categories.items()}
        
        return {
            'categories': category_counts,
            'top_by_category': {
                cat: dict(Counter(reasons).most_common(5)) 
                for cat, reasons in categories.items() 
                if reasons
            }
        }
    
    def _run_correlations(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Run correlation analyses."""
        logger.info("Running correlation analyses")
        
        correlations = {
            'traffic_delays': self.correlation_engine.correlate_traffic_with_delays(data),
            'stockout_cancellations': self.correlation_engine.correlate_stockouts_with_cancellations(data),
            'weather_delays': self.correlation_engine.correlate_weather_with_delays(data),
            'warehouse_failures': self.correlation_engine.correlate_warehouse_with_failures(data),
            'time_patterns': self.correlation_engine.correlate_time_patterns(data)
        }
        
        return correlations
    
    def _identify_patterns(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Identify recurring patterns."""
        logger.info("Identifying patterns")
        
        patterns = {
            'warehouse_bottlenecks': self._find_warehouse_bottlenecks(data),
            'driver_performance': self._analyze_driver_performance(data),
            'route_issues': self._analyze_route_issues(data),
            'time_based_patterns': self._analyze_time_patterns(data)
        }
        
        return patterns
    
    def _find_warehouse_bottlenecks(self, data: pd.DataFrame) -> List[Dict]:
        """Find warehouses with recurring issues."""
        warehouse_stats = data.groupby('warehouse_id').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count',
            'notes': lambda x: x.notna().sum()
        }).reset_index()
        
        warehouse_stats.columns = ['warehouse_id', 'failed_count', 'total_orders', 'issues_logged']
        warehouse_stats['failure_rate'] = (
            warehouse_stats['failed_count'] / warehouse_stats['total_orders'] * 100
        )
        warehouse_stats['issue_rate'] = (
            warehouse_stats['issues_logged'] / warehouse_stats['total_orders'] * 100
        )
        
        # Top problematic warehouses
        top_warehouses = warehouse_stats.nlargest(10, 'failure_rate')[
            ['warehouse_id', 'failure_rate', 'failed_count', 'issue_rate']
        ].to_dict('records')
        
        return top_warehouses
    
    def _analyze_driver_performance(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze driver performance patterns."""
        if 'driver_id' not in data.columns:
            return {}
        
        driver_stats = data.groupby('driver_id').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count',
            'gps_delay_notes': lambda x: x.notna().sum()
        }).reset_index()
        
        driver_stats.columns = ['driver_id', 'failed_count', 'total_orders', 'delay_notes']
        driver_stats['failure_rate'] = (
            driver_stats['failed_count'] / driver_stats['total_orders'] * 100
        )
        
        return {
            'top_failing_drivers': driver_stats.nlargest(10, 'failure_rate')[
                ['driver_id', 'failure_rate', 'failed_count']
            ].to_dict('records'),
            'avg_failure_rate': driver_stats['failure_rate'].mean()
        }
    
    def _analyze_route_issues(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze route-related issues."""
        if 'route_code' not in data.columns:
            return {}
        
        route_stats = data.groupby('route_code').agg({
            'status': lambda x: (x == 'Failed').sum(),
            'order_id': 'count',
            'gps_delay_notes': lambda x: x.notna().sum()
        }).reset_index()
        
        route_stats.columns = ['route_code', 'failed_count', 'total_orders', 'delay_notes']
        route_stats['failure_rate'] = (
            route_stats['failed_count'] / route_stats['total_orders'] * 100
        )
        
        return {
            'top_problematic_routes': route_stats.nlargest(10, 'failure_rate')[
                ['route_code', 'failure_rate', 'failed_count']
            ].to_dict('records')
        }
    
    def _analyze_time_patterns(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze time-based failure patterns."""
        data['order_date'] = pd.to_datetime(data['order_date'])
        data['hour'] = data['order_date'].dt.hour
        
        hourly_failures = data[data['status'] == 'Failed'].groupby('hour').size()
        
        return {
            'peak_failure_hours': hourly_failures.nlargest(5).to_dict(),
            'lowest_failure_hours': hourly_failures.nsmallest(5).to_dict()
        }
    
    def _get_top_issues(self, data: pd.DataFrame) -> List[Dict]:
        """Get top issues across all sources."""
        all_issues = []
        
        # From failure_reason
        failure_reasons = data[data['failure_reason'].notna()]['failure_reason'].value_counts()
        for reason, count in failure_reasons.head(10).items():
            all_issues.append({
                'source': 'order_failure_reason',
                'issue': reason,
                'count': int(count),
                'category': self.text_processor.categorize_failure_reason(reason)
            })
        
        # From warehouse notes
        warehouse_notes = data[data['notes'].notna()]['notes']
        warehouse_issues = []
        for note in warehouse_notes:
            reasons = self.text_processor.extract_from_warehouse_notes(note)
            warehouse_issues.extend(reasons)
        warehouse_counts = Counter(warehouse_issues)
        for issue, count in warehouse_counts.most_common(10):
            all_issues.append({
                'source': 'warehouse_notes',
                'issue': issue,
                'count': count,
                'category': 'Warehouse'
            })
        
        # From fleet notes
        fleet_notes = data[data['gps_delay_notes'].notna()]['gps_delay_notes']
        fleet_issues = []
        for note in fleet_notes:
            reasons = self.text_processor.extract_from_fleet_notes(note)
            fleet_issues.extend(reasons)
        fleet_counts = Counter(fleet_issues)
        for issue, count in fleet_counts.most_common(10):
            all_issues.append({
                'source': 'fleet_notes',
                'issue': issue,
                'count': count,
                'category': 'Fleet'
            })
        
        # Sort by count
        all_issues.sort(key=lambda x: x['count'], reverse=True)
        
        return all_issues[:20]  # Top 20 issues
    
    def get_analysis_results(self) -> Optional[Dict]:
        """Get stored analysis results."""
        return self.analysis_results
