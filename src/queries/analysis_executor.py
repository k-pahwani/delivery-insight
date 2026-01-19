"""
Analysis Executor

Executes appropriate analysis based on query type.
"""
import pandas as pd
import logging
from typing import Dict, Any, Optional

from src.analysis.root_cause_analyzer import RootCauseAnalyzer

logger = logging.getLogger(__name__)


class AnalysisExecutor:
    """
    Executes analysis based on query type and filtered data.
    """
    
    def __init__(self, root_cause_analyzer: RootCauseAnalyzer):
        """
        Initialize AnalysisExecutor.
        
        Args:
            root_cause_analyzer: RootCauseAnalyzer instance
        """
        self.root_cause_analyzer = root_cause_analyzer
    
    def execute_analysis(
        self, 
        data: pd.DataFrame, 
        query_analysis: Dict[str, Any],
        original_query: str
    ) -> Dict[str, Any]:
        """
        Execute analysis based on query type.
        
        Args:
            data: Filtered DataFrame
            query_analysis: Query analysis result
            original_query: Original user query
            
        Returns:
            Analysis results dictionary
        """
        query_type = query_analysis.get('query_type', 'general')
        
        if len(data) == 0:
            return {
                'error': 'No data matches the query filters',
                'query_type': query_type
            }
        
        if query_type == 'root_cause':
            return self._execute_root_cause_analysis(data)
        elif query_type == 'comparison':
            return self._execute_comparison_analysis(data, query_analysis)
        elif query_type == 'trend':
            return self._execute_trend_analysis(data)
        elif query_type == 'performance':
            return self._execute_performance_analysis(data, query_analysis)
        else:
            return self._execute_general_analysis(data)
    
    def _execute_root_cause_analysis(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Execute root cause analysis."""
        logger.info("Executing root cause analysis")
        return self.root_cause_analyzer.analyze(data)
    
    def _execute_comparison_analysis(
        self, 
        data: pd.DataFrame, 
        query_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute comparison analysis."""
        logger.info("Executing comparison analysis")
        
        comparison = query_analysis.get('comparison', {})
        comparison_type = comparison.get('type')
        
        if comparison_type == 'between_entities':
            entities = comparison.get('entities', [])
            
            # Extract cities from comparison entities
            if len(entities) >= 2:
                city1 = None
                city2 = None
                
                # Try to extract cities from entities list
                for entity in entities:
                    if isinstance(entity, dict):
                        if 'city' in entity:
                            if city1 is None:
                                city1 = entity['city']
                            elif city2 is None:
                                city2 = entity['city']
                    elif isinstance(entity, str):
                        # Direct city name
                        if city1 is None:
                            city1 = entity
                        elif city2 is None:
                            city2 = entity
                
                # Fallback: try to get cities from query_analysis entities
                if city1 and city2:
                    return self._compare_cities(data, city1, city2)
                elif query_analysis.get('entities', {}).get('cities'):
                    cities_list = query_analysis['entities']['cities']
                    if isinstance(cities_list, list) and len(cities_list) >= 2:
                        return self._compare_cities(data, cities_list[0], cities_list[1])
                
                # Try warehouse comparison
                if len(entities) >= 2 and 'warehouse' in str(entities[0]).lower():
                    return self._compare_warehouses(data, entities[0], entities[1])
        
        # Default: compare time periods or other dimensions
        return self._general_comparison(data)
    
    def _compare_cities(
        self, 
        data: pd.DataFrame, 
        city1: str, 
        city2: str
    ) -> Dict[str, Any]:
        """Compare two cities."""
        city1_data = data[data['city'].str.contains(city1, case=False, na=False)]
        city2_data = data[data['city'].str.contains(city2, case=False, na=False)]
        
        return {
            'entity1': {
                'name': city1,
                'failure_rate': self._calculate_failure_rate(city1_data),
                'avg_delay': self._calculate_avg_delay(city1_data),
                'total_orders': len(city1_data)
            },
            'entity2': {
                'name': city2,
                'failure_rate': self._calculate_failure_rate(city2_data),
                'avg_delay': self._calculate_avg_delay(city2_data),
                'total_orders': len(city2_data)
            }
        }
    
    def _compare_warehouses(
        self, 
        data: pd.DataFrame, 
        warehouse1: Any, 
        warehouse2: Any
    ) -> Dict[str, Any]:
        """Compare two warehouses."""
        warehouse1_data = data[data['warehouse_id'] == warehouse1]
        warehouse2_data = data[data['warehouse_id'] == warehouse2]
        
        return {
            'entity1': {
                'warehouse_id': warehouse1,
                'failure_rate': self._calculate_failure_rate(warehouse1_data),
                'total_orders': len(warehouse1_data)
            },
            'entity2': {
                'warehouse_id': warehouse2,
                'failure_rate': self._calculate_failure_rate(warehouse2_data),
                'total_orders': len(warehouse2_data)
            }
        }
    
    def _general_comparison(self, data: pd.DataFrame) -> Dict[str, Any]:
        """General comparison analysis."""
        return {
            'comparison_type': 'general',
            'summary': self._get_summary_stats(data)
        }
    
    def _execute_trend_analysis(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Execute trend analysis."""
        logger.info("Executing trend analysis")
        
        data['order_date'] = pd.to_datetime(data['order_date'])
        data['month'] = data['order_date'].dt.to_period('M')
        
        trends = data.groupby('month').agg({
            'order_id': 'count',
            'status': lambda x: (x == 'Failed').sum()
        }).reset_index()
        
        trends['failure_rate'] = (trends['status'] / trends['order_id'] * 100).round(2)
        trends['month_str'] = trends['month'].astype(str)
        
        overall_trend = 'increasing' if trends['failure_rate'].iloc[-1] > trends['failure_rate'].iloc[0] else 'decreasing'
        
        return {
            'trend_data': trends[['month_str', 'order_id', 'failure_rate']].to_dict('records'),
            'overall_trend': overall_trend,
            'current_failure_rate': float(trends['failure_rate'].iloc[-1]),
            'previous_failure_rate': float(trends['failure_rate'].iloc[0])
        }
    
    def _execute_performance_analysis(
        self, 
        data: pd.DataFrame, 
        query_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute performance analysis."""
        logger.info("Executing performance analysis")
        
        return {
            'total_orders': len(data),
            'failure_rate': self._calculate_failure_rate(data),
            'avg_delay': self._calculate_avg_delay(data),
            'top_failure_reasons': self._get_top_failure_reasons(data),
            'summary_stats': self._get_summary_stats(data)
        }
    
    def _execute_general_analysis(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Execute general analysis."""
        logger.info("Executing general analysis")
        
        # Use root cause analyzer for comprehensive analysis
        root_cause_results = self.root_cause_analyzer.analyze(data)
        
        return {
            'summary_stats': root_cause_results.get('summary', {}),
            'root_causes': root_cause_results.get('categorized_causes', {}),
            'top_issues': root_cause_results.get('top_issues', []),
            'correlations': root_cause_results.get('correlations', {})
        }
    
    def _calculate_failure_rate(self, data: pd.DataFrame) -> float:
        """Calculate failure rate percentage."""
        if len(data) == 0:
            return 0.0
        failed = len(data[data['status'] == 'Failed'])
        return round((failed / len(data)) * 100, 2)
    
    def _calculate_avg_delay(self, data: pd.DataFrame) -> float:
        """Calculate average delay in hours."""
        delivered = data[
            (data['status'] == 'Delivered') & 
            (data['actual_delivery_date'].notna()) &
            (data['promised_delivery_date'].notna())
        ].copy()
        
        if len(delivered) == 0:
            return 0.0
        
        delivered['delay'] = (
            pd.to_datetime(delivered['actual_delivery_date']) - 
            pd.to_datetime(delivered['promised_delivery_date'])
        ).dt.total_seconds() / 3600
        
        return round(delivered['delay'].mean(), 2)
    
    def _get_top_failure_reasons(self, data: pd.DataFrame, top_n: int = 5) -> Dict[str, int]:
        """Get top failure reasons."""
        failed = data[data['status'] == 'Failed']
        if len(failed) == 0:
            return {}
        
        reasons = failed['failure_reason'].value_counts().head(top_n)
        return reasons.to_dict()
    
    def _get_summary_stats(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Get summary statistics."""
        return {
            'total_orders': len(data),
            'failed_orders': len(data[data['status'] == 'Failed']),
            'delivered_orders': len(data[data['status'] == 'Delivered']),
            'returned_orders': len(data[data['status'] == 'Returned']),
            'failure_rate': self._calculate_failure_rate(data),
            'success_rate': round((len(data[data['status'] == 'Delivered']) / len(data) * 100), 2) if len(data) > 0 else 0
        }
