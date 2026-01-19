"""
Query Intent Analyzer

Uses OpenAI to understand query intent and extract structured information.
"""
import json
import logging
from typing import Dict, Any, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)


class QueryIntentAnalyzer:
    """
    Analyzes natural language queries using OpenAI to extract intent and structure.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize QueryIntentAnalyzer.
        
        Args:
            api_key: OpenAI API key (if None, will try to get from environment)
        """
        try:
            if api_key:
                self.client = OpenAI(api_key=api_key)
            else:
                self.client = OpenAI()
        except Exception as e:
            logger.warning(f"OpenAI client initialization issue: {e}")
            self.client = None
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze query intent using OpenAI.
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary with query analysis results
        """
        if not self.client:
            return self._fallback_analysis(query)
        
        try:
            system_prompt = """You are a data analysis assistant for a logistics/delivery system.
Analyze queries and extract structured information.

Available entities:
- Cities: Mumbai, Delhi (or New Delhi), Bangalore (or Bengaluru), Chennai, Pune, etc.
- Warehouses: identified by ID (1-50)
- Drivers: identified by ID
- Clients: identified by ID
- Time periods: dates, months, relative dates (yesterday, last week)

Available metrics:
- failure_rate, delay_time, delivery_count, complaint_count
- root_causes, trends, comparisons

IMPORTANT: For comparison queries (e.g., "compare between X and Y"), extract ALL entities being compared.
- If comparing cities, extract ALL cities mentioned in the "entities" field as an array: {"cities": ["Mumbai", "Delhi"]}
- For comparison queries, also populate the "comparison" field with type "between_entities" and list all entities

Return JSON with:
{
    "query_type": "root_cause" | "comparison" | "trend" | "performance" | "general",
    "entities": {"city": "..." OR "cities": ["...", "..."], "warehouse_id": ..., "client_id": ..., etc.},
    "metrics": ["failure_rate", "delay_time", ...],
    "time_period": {"type": "absolute" | "relative", "value": "..."},
    "comparison": {"type": "between_entities" | "over_time", "entities": [{"city": "..."}, {"city": "..."}]},
    "analysis_focus": "what the user wants to know"
}"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Query: {query}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=500
            )
            
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Query analyzed: type={result.get('query_type')}")
            return result
            
        except Exception as e:
            logger.warning(f"OpenAI analysis failed: {e}, using fallback")
            return self._fallback_analysis(query)
    
    def _fallback_analysis(self, query: str) -> Dict[str, Any]:
        """
        Fallback keyword-based intent analysis.
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary with basic query analysis
        """
        query_lower = query.lower()
        
        intent = {
            'query_type': 'general',
            'entities': {},
            'metrics': [],
            'analysis_focus': query
        }
        
        # Detect query type
        if any(word in query_lower for word in ['compare', 'comparison', 'vs', 'versus', 'between']):
            intent['query_type'] = 'comparison'
        elif any(word in query_lower for word in ['trend', 'over time', 'pattern', 'history']):
            intent['query_type'] = 'trend'
        elif any(word in query_lower for word in ['why', 'reason', 'cause', 'root cause', 'what caused']):
            intent['query_type'] = 'root_cause'
        elif any(word in query_lower for word in ['performance', 'how well', 'efficiency']):
            intent['query_type'] = 'performance'
        
        # Extract city mentions - extract ALL cities for comparison queries
        city_list = ['mumbai', 'delhi', 'new delhi', 'bangalore', 'bengaluru', 'chennai', 'pune', 
                     'ahmedabad', 'surat', 'nagpur', 'mysuru', 'coimbatore']
        found_cities = []
        for city in city_list:
            if city in query_lower:
                # Handle "New Delhi" vs "Delhi"
                if city == 'delhi' and 'new delhi' in query_lower:
                    continue  # Skip "delhi" if "new delhi" is present
                found_cities.append(city.title() if ' ' in city else city.capitalize())
        
        # For comparison queries, store all cities; otherwise store single city
        if intent['query_type'] == 'comparison' and len(found_cities) > 0:
            intent['entities']['cities'] = found_cities
            # Also populate comparison entities
            intent['comparison'] = {
                'type': 'between_entities',
                'entities': [{'city': city} for city in found_cities]
            }
        elif len(found_cities) > 0:
            intent['entities']['city'] = found_cities[0]
        
        # Extract time mentions
        if 'yesterday' in query_lower:
            intent['time_period'] = {'type': 'relative', 'value': 'yesterday'}
        elif 'last week' in query_lower or 'past week' in query_lower:
            intent['time_period'] = {'type': 'relative', 'value': 'last week'}
        elif 'last month' in query_lower or 'past month' in query_lower:
            intent['time_period'] = {'type': 'relative', 'value': 'last month'}
        
        # Extract warehouse mentions
        warehouse_match = re.search(r'warehouse\s+(\d+)', query_lower)
        if warehouse_match:
            intent['entities']['warehouse_id'] = int(warehouse_match.group(1))
        
        # Extract client mentions
        client_match = re.search(r'client\s+(\d+)', query_lower)
        if client_match:
            intent['entities']['client_id'] = int(client_match.group(1))
        
        return intent


# Fix import
import re
