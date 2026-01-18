"""
Natural Language Query Processor

Main processor that handles natural language queries end-to-end.
"""
import json
import logging
from typing import Dict, Any, Optional, List
from openai import OpenAI

from src.queries.query_intent_analyzer import QueryIntentAnalyzer
from src.queries.entity_extractor import EntityExtractor
from src.queries.data_filter import DataFilter
from src.queries.analysis_executor import AnalysisExecutor

logger = logging.getLogger(__name__)


class NaturalLanguageQueryProcessor:
    """
    Processes natural language queries about delivery failures and logistics.
    """
    
    def __init__(
        self, 
        data_aggregator,
        root_cause_analyzer,
        api_key: Optional[str] = None
    ):
        """
        Initialize NaturalLanguageQueryProcessor.
        
        Args:
            data_aggregator: DataAggregator instance
            root_cause_analyzer: RootCauseAnalyzer instance
            api_key: OpenAI API key (optional)
        """
        self.data_aggregator = data_aggregator
        self.root_cause_analyzer = root_cause_analyzer
        
        # Get aggregated data
        self.data = data_aggregator.get_aggregated_data()
        
        # Initialize components
        self.query_intent_analyzer = QueryIntentAnalyzer(api_key=api_key)
        self.entity_extractor = EntityExtractor(self.data)
        self.data_filter = DataFilter(self.data)
        self.analysis_executor = AnalysisExecutor(root_cause_analyzer)
        
        # Initialize OpenAI client for insight generation
        try:
            if api_key:
                self.openai_client = OpenAI(api_key=api_key)
            else:
                self.openai_client = OpenAI()
        except Exception as e:
            logger.warning(f"OpenAI client initialization issue: {e}")
            self.openai_client = None
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process natural language query and return insights.
        
        Args:
            user_query: Natural language question from user
            
        Returns:
            Dictionary with query results and insights
        """
        logger.info(f"Processing query: {user_query}")
        
        try:
            # Step 1: Analyze query intent
            query_analysis = self.query_intent_analyzer.analyze_query(user_query)
            
            # Step 2: Extract entities
            entities = self.entity_extractor.extract_entities(query_analysis)
            
            # Step 3: Parse time period
            time_period = query_analysis.get('time_period')
            date_range = None
            if time_period:
                date_range = self.entity_extractor.parse_time_period(time_period)
            
            # Step 4: Build filters
            filters = {
                **entities,
                'date_range': date_range
            }
            
            # Step 5: Filter data
            filtered_data = self.data_filter.apply_filters(filters)
            
            # Step 6: Execute analysis
            analysis_results = self.analysis_executor.execute_analysis(
                filtered_data,
                query_analysis,
                user_query
            )
            
            # Step 7: Generate insight
            insight = self._generate_insight(
                user_query,
                analysis_results,
                query_analysis,
                filters
            )
            
            # Step 8: Generate recommendations
            recommendations = self._generate_recommendations(
                analysis_results,
                query_analysis
            )
            
            return {
                'query': user_query,
                'insight': insight,
                'recommendations': recommendations,
                'data_summary': self.data_filter.get_filter_summary(filtered_data),
                'analysis_results': self._summarize_analysis_results(analysis_results),
                'filters_applied': {k: v for k, v in filters.items() if v is not None},
                'query_type': query_analysis.get('query_type')
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}", exc_info=True)
            return self._handle_error(user_query, e)
    
    def _generate_insight(
        self,
        original_query: str,
        analysis_results: Dict[str, Any],
        query_analysis: Dict[str, Any],
        filters: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable insight using OpenAI.
        
        Args:
            original_query: Original user query
            analysis_results: Analysis results
            query_analysis: Query analysis
            filters: Applied filters
            
        Returns:
            Natural language insight
        """
        if not self.openai_client:
            return self._fallback_insight_generation(analysis_results, query_analysis)
        
        try:
            system_prompt = """You are a logistics operations analyst. 
Generate clear, actionable insights from data analysis results.
Write in a professional but accessible tone.
Include specific numbers, percentages, and recommendations.
Keep insights concise (2-4 paragraphs)."""
            
            # Prepare analysis summary for OpenAI
            analysis_summary = self._prepare_analysis_summary(analysis_results)
            
            user_prompt = f"""
User asked: "{original_query}"

Query type: {query_analysis.get('query_type')}
Analysis focus: {query_analysis.get('analysis_focus', 'general analysis')}
Filters applied: {filters}

Analysis Results:
{json.dumps(analysis_summary, indent=2, default=str)}

Generate a comprehensive insight that:
1. Directly answers the user's question
2. Includes relevant statistics and numbers
3. Identifies key patterns or issues
4. Provides actionable recommendations if applicable
5. Is written in clear, natural language (2-4 paragraphs)
"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.warning(f"OpenAI insight generation failed: {e}, using fallback")
            return self._fallback_insight_generation(analysis_results, query_analysis)
    
    def _generate_recommendations(
        self,
        analysis_results: Dict[str, Any],
        query_analysis: Dict[str, Any]
    ) -> List[str]:
        """
        Generate actionable recommendations.
        
        Args:
            analysis_results: Analysis results
            query_analysis: Query analysis
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Extract recommendations from analysis
        if 'top_issues' in analysis_results:
            top_issues = analysis_results['top_issues'][:3]
            for issue in top_issues:
                category = issue.get('category', '')
                source = issue.get('source', '')
                
                if category == 'Warehouse':
                    recommendations.append(
                        f"Address {issue.get('issue', 'warehouse issues')} - "
                        f"consider reviewing warehouse {source} operations"
                    )
                elif category == 'Fleet':
                    recommendations.append(
                        f"Improve {issue.get('issue', 'fleet issues')} - "
                        f"consider driver training or route optimization"
                    )
                elif category == 'External':
                    recommendations.append(
                        f"Plan for {issue.get('issue', 'external factors')} - "
                        f"consider buffer time or alternative routes"
                    )
        
        # Add recommendations from correlations
        if 'correlations' in analysis_results:
            correlations = analysis_results['correlations']
            
            if 'warehouse_failures' in correlations:
                warehouse_corr = correlations['warehouse_failures']
                if 'top_failing_warehouses' in warehouse_corr:
                    top_warehouse = warehouse_corr['top_failing_warehouses'][0] if warehouse_corr['top_failing_warehouses'] else None
                    if top_warehouse:
                        recommendations.append(
                            f"Warehouse {top_warehouse.get('warehouse_id')} has high failure rate "
                            f"({top_warehouse.get('failure_rate', 0):.1f}%) - "
                            f"investigate and provide additional support"
                        )
        
        # Add time-based recommendations
        if 'time_patterns' in analysis_results:
            time_patterns = analysis_results.get('time_patterns', {})
            if 'peak_failure_hours' in time_patterns:
                peak_hours = list(time_patterns['peak_failure_hours'].keys())[:2]
                if peak_hours:
                    recommendations.append(
                        f"Peak failure hours: {', '.join(map(str, peak_hours))} - "
                        f"consider increasing staffing during these hours"
                    )
        
        return recommendations[:5]  # Limit to top 5
    
    def _prepare_analysis_summary(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare analysis results summary for OpenAI."""
        summary = {}
        
        # Extract key metrics
        if 'summary' in analysis_results:
            summary['summary'] = analysis_results['summary']
        elif 'summary_stats' in analysis_results:
            summary['summary'] = analysis_results['summary_stats']
        
        # Extract top issues
        if 'top_issues' in analysis_results:
            summary['top_issues'] = analysis_results['top_issues'][:5]
        
        # Extract failure reasons
        if 'failure_reasons' in analysis_results:
            failure_reasons = analysis_results['failure_reasons']
            summary['failure_reasons'] = {
                k: dict(list(v.items())[:5]) if isinstance(v, dict) else v
                for k, v in failure_reasons.items()
            }
        
        # Extract categorized causes
        if 'categorized_causes' in analysis_results:
            summary['categorized_causes'] = analysis_results['categorized_causes']
        
        return summary
    
    def _summarize_analysis_results(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create summary of analysis results."""
        summary = {}
        
        # Extract key numbers
        if 'summary' in analysis_results:
            summary['total_orders'] = analysis_results['summary'].get('total_orders', 0)
            summary['failure_rate'] = analysis_results['summary'].get('failure_rate', 0)
        elif 'summary_stats' in analysis_results:
            summary['total_orders'] = analysis_results['summary_stats'].get('total_orders', 0)
            summary['failure_rate'] = analysis_results['summary_stats'].get('failure_rate', 0)
        
        # Extract top issues count
        if 'top_issues' in analysis_results:
            summary['top_issues_count'] = len(analysis_results['top_issues'])
        
        return summary
    
    def _fallback_insight_generation(
        self,
        analysis_results: Dict[str, Any],
        query_analysis: Dict[str, Any]
    ) -> str:
        """Fallback insight generation without OpenAI."""
        insight_parts = []
        
        # Add summary
        if 'summary' in analysis_results:
            summary = analysis_results['summary']
            insight_parts.append(
                f"Analysis of {summary.get('total_orders', 0)} orders shows a "
                f"failure rate of {summary.get('failure_rate', 0):.2f}%."
            )
        elif 'summary_stats' in analysis_results:
            stats = analysis_results['summary_stats']
            insight_parts.append(
                f"Analysis of {stats.get('total_orders', 0)} orders shows a "
                f"failure rate of {stats.get('failure_rate', 0):.2f}%."
            )
        
        # Add top issues
        if 'top_issues' in analysis_results and analysis_results['top_issues']:
            top_issue = analysis_results['top_issues'][0]
            insight_parts.append(
                f"The top issue identified is {top_issue.get('issue', 'unknown')} "
                f"with {top_issue.get('count', 0)} occurrences."
            )
        
        # Add categorized causes
        if 'categorized_causes' in analysis_results:
            categories = analysis_results['categorized_causes'].get('categories', {})
            if categories:
                top_category = max(categories.items(), key=lambda x: x[1])
                insight_parts.append(
                    f"The primary root cause category is {top_category[0]} "
                    f"with {top_category[1]} occurrences."
                )
        
        return " ".join(insight_parts) if insight_parts else "Analysis completed. Review the data summary for details."
    
    def _handle_error(self, query: str, error: Exception) -> Dict[str, Any]:
        """Handle errors gracefully."""
        logger.error(f"Error processing query: {query}", exc_info=True)
        return {
            'query': query,
            'error': str(error),
            'insight': f"I encountered an error processing your query: {str(error)}. Please try rephrasing your question or check the data availability.",
            'recommendations': [],
            'data_summary': {},
            'analysis_results': {}
        }
