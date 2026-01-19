"""
Entity Extractor

Extracts entities (cities, warehouses, dates, etc.) from queries and data.
"""
import pandas as pd
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)


class EntityExtractor:
    """
    Extracts entities from queries and validates against available data.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize EntityExtractor with data for validation.
        
        Args:
            data: Aggregated DataFrame for entity validation
        """
        self.data = data
        self.available_entities = self._load_available_entities()
    
    def _load_available_entities(self) -> Dict[str, List]:
        """Load available entities from data."""
        entities = {
            'cities': [],
            'states': [],
            'warehouses': [],
            'clients': [],
            'drivers': []
        }
        
        if 'city' in self.data.columns:
            entities['cities'] = sorted(self.data['city'].dropna().unique().tolist())
        
        if 'state' in self.data.columns:
            entities['states'] = sorted(self.data['state'].dropna().unique().tolist())
        
        if 'warehouse_id' in self.data.columns:
            entities['warehouses'] = sorted(self.data['warehouse_id'].dropna().unique().tolist())
        
        if 'client_id' in self.data.columns:
            entities['clients'] = sorted(self.data['client_id'].dropna().unique().tolist())
        
        if 'driver_id' in self.data.columns:
            entities['drivers'] = sorted(self.data['driver_id'].dropna().unique().tolist())
        
        return entities
    
    def extract_entities(self, query_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and validate entities from query analysis.
        
        Args:
            query_analysis: Query analysis result from OpenAI
            
        Returns:
            Dictionary of extracted and validated entities
        """
        entities = query_analysis.get('entities', {})
        extracted = {}
        
        # Extract city/cities - handle both single and multiple cities
        if 'cities' in entities:
            # Multiple cities (for comparison queries)
            cities_list = entities['cities']
            if isinstance(cities_list, list):
                matched_cities = []
                for city_name in cities_list:
                    matched = self._match_city(city_name)
                    if matched:
                        matched_cities.append(matched)
                if matched_cities:
                    extracted['cities'] = matched_cities
        elif 'city' in entities:
            # Single city
            city = self._match_city(entities['city'])
            if city:
                extracted['city'] = city
        
        # Extract state
        if 'state' in entities:
            state = self._match_state(entities['state'])
            if state:
                extracted['state'] = state
        
        # Extract warehouse
        if 'warehouse_id' in entities or 'warehouse' in entities:
            warehouse_id = entities.get('warehouse_id') or entities.get('warehouse')
            if warehouse_id:
                warehouse_id = self._validate_warehouse(warehouse_id)
                if warehouse_id:
                    extracted['warehouse_id'] = warehouse_id
        
        # Extract client
        if 'client_id' in entities or 'client' in entities:
            client_id = entities.get('client_id') or entities.get('client')
            if client_id:
                client_id = self._validate_client(client_id)
                if client_id:
                    extracted['client_id'] = client_id
        
        # Extract driver
        if 'driver_id' in entities or 'driver' in entities:
            driver_id = entities.get('driver_id') or entities.get('driver')
            if driver_id:
                driver_id = self._validate_driver(driver_id)
                if driver_id:
                    extracted['driver_id'] = driver_id
        
        return extracted
    
    def _match_city(self, city_name: str) -> Optional[str]:
        """Match city name to available cities."""
        if not city_name:
            return None
        
        city_lower = str(city_name).lower().strip()
        
        # Handle special cases: "Delhi" should match "New Delhi"
        if city_lower == 'delhi':
            city_lower = 'new delhi'
        
        # Exact match
        for city in self.available_entities['cities']:
            if city.lower() == city_lower:
                return city
        
        # Partial match (check if query city is contained in data city or vice versa)
        for city in self.available_entities['cities']:
            city_data_lower = city.lower()
            # Check if query city name is contained in data city name
            if city_lower in city_data_lower:
                return city
            # Check if data city name (without common prefixes) matches query
            # e.g., "New Delhi" -> "Delhi" should match
            city_without_prefix = city_data_lower.replace('new ', '').replace('old ', '')
            if city_lower == city_without_prefix or city_lower in city_without_prefix:
                return city
        
        return None
    
    def _match_state(self, state_name: str) -> Optional[str]:
        """Match state name to available states."""
        if not state_name:
            return None
        
        state_lower = str(state_name).lower()
        
        for state in self.available_entities['states']:
            if state.lower() == state_lower:
                return state
        
        return None
    
    def _validate_warehouse(self, warehouse_id: Any) -> Optional[int]:
        """Validate warehouse ID."""
        try:
            warehouse_id = int(warehouse_id)
            if warehouse_id in self.available_entities['warehouses']:
                return warehouse_id
        except (ValueError, TypeError):
            pass
        return None
    
    def _validate_client(self, client_id: Any) -> Optional[int]:
        """Validate client ID."""
        try:
            client_id = int(client_id)
            if client_id in self.available_entities['clients']:
                return client_id
        except (ValueError, TypeError):
            pass
        return None
    
    def _validate_driver(self, driver_id: Any) -> Optional[int]:
        """Validate driver ID."""
        try:
            driver_id = int(driver_id)
            if driver_id in self.available_entities['drivers']:
                return driver_id
        except (ValueError, TypeError):
            pass
        return None
    
    def parse_time_period(self, time_period: Dict[str, Any]) -> Optional[tuple]:
        """
        Parse time period from query analysis.
        
        Args:
            time_period: Time period dict with 'type' and 'value'
            
        Returns:
            Tuple of (start_date, end_date) or None
        """
        if not time_period:
            return None
        
        period_type = time_period.get('type')
        period_value = time_period.get('value', '')
        
        if period_type == 'relative':
            return self._parse_relative_date(period_value)
        elif period_type == 'absolute':
            return self._parse_absolute_date(period_value)
        
        return None
    
    def _parse_relative_date(self, date_str: str) -> Optional[tuple]:
        """Parse relative dates like 'yesterday', 'last week'."""
        if not date_str:
            return None
        
        today = datetime.now()
        date_str_lower = str(date_str).lower()
        
        if 'yesterday' in date_str_lower:
            date = today - timedelta(days=1)
            return (date.date(), date.date())
        elif 'last week' in date_str_lower or 'past week' in date_str_lower:
            end = today - timedelta(days=today.weekday() + 1)
            start = end - timedelta(days=6)
            return (start.date(), end.date())
        elif 'last month' in date_str_lower or 'past month' in date_str_lower:
            first_day = today.replace(day=1) - timedelta(days=1)
            start = first_day.replace(day=1)
            end = today.replace(day=1) - timedelta(days=1)
            return (start.date(), end.date())
        elif 'last 7 days' in date_str_lower or 'past 7 days' in date_str_lower:
            end = today.date()
            start = end - timedelta(days=6)
            return (start, end)
        elif 'last 30 days' in date_str_lower or 'past 30 days' in date_str_lower:
            end = today.date()
            start = end - timedelta(days=29)
            return (start, end)
        
        return None
    
    def _parse_absolute_date(self, date_str: str) -> Optional[tuple]:
        """Parse absolute dates."""
        if not date_str:
            return None
        
        # Try different date formats
        date_formats = [
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%B %d, %Y',
            '%b %d, %Y'
        ]
        
        for fmt in date_formats:
            try:
                date = datetime.strptime(str(date_str), fmt)
                return (date.date(), date.date())
            except ValueError:
                continue
        
        # Try month name parsing (e.g., "August", "August 2025")
        month_names = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        date_str_lower = str(date_str).lower()
        for month_name, month_num in month_names.items():
            if month_name in date_str_lower:
                # Extract year if present
                year_match = re.search(r'\d{4}', date_str)
                year = int(year_match.group()) if year_match else datetime.now().year
                
                # Get first and last day of month
                start = datetime(year, month_num, 1).date()
                if month_num == 12:
                    end = datetime(year + 1, 1, 1).date() - timedelta(days=1)
                else:
                    end = datetime(year, month_num + 1, 1).date() - timedelta(days=1)
                
                return (start, end)
        
        return None
    
    def get_available_entities(self) -> Dict[str, List]:
        """Get available entities for reference."""
        return self.available_entities
