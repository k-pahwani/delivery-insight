"""
Text Processing Utilities

Extracts and processes unstructured text from notes fields.
"""
import re
import logging
from typing import List, Dict, Optional
from collections import Counter

logger = logging.getLogger(__name__)


class TextProcessor:
    """
    Processes unstructured text to extract failure reasons and patterns.
    """
    
    # Pattern definitions for common failure reasons
    WAREHOUSE_PATTERNS = {
        'stock_delay': [
            r'stock\s+delay',
            r'stockout',
            r'out\s+of\s+stock',
            r'inventory\s+issue',
            r'stock\s+unavailable'
        ],
        'slow_packing': [
            r'slow\s+packing',
            r'packing\s+delay',
            r'packing\s+issue',
            r'packaging\s+delay'
        ],
        'system_issue': [
            r'system\s+issue',
            r'system\s+error',
            r'system\s+down',
            r'technical\s+issue',
            r'software\s+problem'
        ]
    }
    
    FLEET_PATTERNS = {
        'address_not_found': [
            r'address\s+not\s+found',
            r'wrong\s+address',
            r'invalid\s+address',
            r'incorrect\s+address',
            r'address\s+issue'
        ],
        'breakdown': [
            r'breakdown',
            r'vehicle\s+breakdown',
            r'vehicle\s+issue',
            r'mechanical\s+problem',
            r'vehicle\s+failure'
        ],
        'heavy_congestion': [
            r'heavy\s+congestion',
            r'traffic\s+congestion',
            r'traffic\s+jam',
            r'heavy\s+traffic',
            r'congestion'
        ]
    }
    
    EXTERNAL_PATTERNS = {
        'traffic': [
            r'heavy\s+traffic',
            r'traffic\s+congestion',
            r'traffic\s+jam',
            r'road\s+blocked'
        ],
        'weather': [
            r'rain',
            r'fog',
            r'storm',
            r'weather\s+disruption',
            r'bad\s+weather'
        ],
        'event': [
            r'strike',
            r'holiday',
            r'festival',
            r'event'
        ]
    }
    
    def __init__(self):
        """Initialize the TextProcessor."""
        self.compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Compile all regex patterns for efficient matching."""
        compiled = {}
        
        for category, patterns in [
            ('warehouse', self.WAREHOUSE_PATTERNS),
            ('fleet', self.FLEET_PATTERNS),
            ('external', self.EXTERNAL_PATTERNS)
        ]:
            compiled[category] = {}
            for key, pattern_list in patterns.items():
                compiled[category][key] = [
                    re.compile(pattern, re.IGNORECASE) for pattern in pattern_list
                ]
        
        return compiled
    
    def extract_failure_reasons(self, text: Optional[str]) -> List[str]:
        """
        Extract failure reasons from text.
        
        Args:
            text: Text to analyze (can be None)
            
        Returns:
            List of identified failure reasons
        """
        if not text or pd.isna(text):
            return []
        
        reasons = []
        text_lower = str(text).lower()
        
        # Check warehouse patterns
        for reason, patterns in self.compiled_patterns['warehouse'].items():
            if any(pattern.search(text_lower) for pattern in patterns):
                reasons.append(f"warehouse_{reason}")
        
        # Check fleet patterns
        for reason, patterns in self.compiled_patterns['fleet'].items():
            if any(pattern.search(text_lower) for pattern in patterns):
                reasons.append(f"fleet_{reason}")
        
        # Check external patterns
        for reason, patterns in self.compiled_patterns['external'].items():
            if any(pattern.search(text_lower) for pattern in patterns):
                reasons.append(f"external_{reason}")
        
        return reasons
    
    def extract_from_warehouse_notes(self, notes: Optional[str]) -> List[str]:
        """
        Extract failure reasons from warehouse notes.
        
        Args:
            notes: Warehouse log notes
            
        Returns:
            List of failure reasons
        """
        return self.extract_failure_reasons(notes)
    
    def extract_from_fleet_notes(self, notes: Optional[str]) -> List[str]:
        """
        Extract failure reasons from fleet log notes.
        
        Args:
            notes: Fleet log GPS delay notes
            
        Returns:
            List of failure reasons
        """
        return self.extract_failure_reasons(notes)
    
    def categorize_failure_reason(self, reason: Optional[str]) -> str:
        """
        Categorize a failure reason into high-level categories.
        
        Args:
            reason: Failure reason string
            
        Returns:
            Category: 'Warehouse', 'Fleet', 'External', 'Customer', 'Unknown'
        """
        if not reason or pd.isna(reason):
            return 'Unknown'
        
        reason_lower = str(reason).lower()
        
        # Warehouse-related
        if any(keyword in reason_lower for keyword in [
            'stock', 'warehouse', 'packing', 'system issue', 'inventory'
        ]):
            return 'Warehouse'
        
        # Fleet-related
        if any(keyword in reason_lower for keyword in [
            'address', 'breakdown', 'driver', 'vehicle', 'route', 'congestion'
        ]):
            return 'Fleet'
        
        # External-related
        if any(keyword in reason_lower for keyword in [
            'traffic', 'weather', 'strike', 'holiday', 'festival', 'event'
        ]):
            return 'External'
        
        # Customer-related
        if any(keyword in reason_lower for keyword in [
            'customer', 'address', 'incorrect address', 'wrong address'
        ]):
            return 'Customer'
        
        return 'Unknown'
    
    def get_top_failure_reasons(self, reasons_list: List[List[str]], top_n: int = 10) -> Dict[str, int]:
        """
        Get top failure reasons from a list of reason lists.
        
        Args:
            reasons_list: List of lists of failure reasons
            top_n: Number of top reasons to return
            
        Returns:
            Dictionary of reason -> count
        """
        all_reasons = []
        for reasons in reasons_list:
            all_reasons.extend(reasons)
        
        counter = Counter(all_reasons)
        return dict(counter.most_common(top_n))


# Fix import
import pandas as pd
