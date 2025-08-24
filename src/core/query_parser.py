#!/usr/bin/env python3
"""
Query Parser
Parses natural language queries to extract KPI, dimension, and value information
"""

import re
from typing import Dict, Optional, List

class QueryParser:
    """Parses natural language queries for anomaly analysis"""
    
    def __init__(self):
        # Common KPI patterns
        self.kpi_patterns = {
            'total_revenue': r'\b(revenue|total_revenue|sales)\b',
            'num_orders': r'\b(orders|num_orders|order_volume)\b',
            'num_customers': r'\b(customers|customer_count|num_customers|customer)\b',
            'aov': r'\b(aov|average_order_value|avg_order_value)\b',
            'arpu': r'\b(arpu|average_revenue_per_user|avg_revenue_per_user)\b'
        }
        
        # Common dimension patterns
        self.dimension_patterns = {
            'country_level': r'\b(country|nation)\b',
            'state_level': r'\b(state|province|region)\b',
            'city_level': r'\b(city|town|municipality)\b',
            'category_level': r'\b(category|product_category|item_category)\b',
            'product_level': r'\b(product|item|sku)\b'
        }
        
        # Common anomaly words (including common typos)
        self.anomaly_words = [
            'declining', 'decreasing', 'dropping', 'falling', 'down',
            'anomalous', 'anomaly', 'anomlaous', 'anomly', 'abnormal', 'unusual', 'strange',
            'problem', 'issue', 'concern', 'trouble', 'bad', 'poor'
        ]
    
    def parse_query(self, query: str) -> Optional[Dict]:
        """
        Parse a natural language query to extract analysis parameters
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary with parsed parameters or None if parsing fails
        """
        query_lower = query.lower()
        
        # Extract KPI
        kpi = self._extract_kpi(query_lower)
        if not kpi:
            return None
        
        # Extract dimension level and value
        dimension_info = self._extract_dimension(query_lower)
        if not dimension_info:
            return None
        
        # Check if query mentions anomaly
        has_anomaly = any(word in query_lower for word in self.anomaly_words)
        
        return {
            'kpi': kpi,
            'level': dimension_info['level'],
            'value': dimension_info['value'],
            'has_anomaly': has_anomaly,
            'original_query': query
        }
    
    def _extract_kpi(self, query: str) -> Optional[str]:
        """Extract KPI from query"""
        for kpi, pattern in self.kpi_patterns.items():
            if re.search(pattern, query):
                return kpi
        return None
    
    def _extract_dimension(self, query: str) -> Optional[Dict]:
        """Extract dimension level and value from query"""
        # First, try to find specific dimension values in the data
        # This is a simplified approach - in a real system, you'd have a database of values
        
        # Common values to look for (including common typos)
        common_values = {
            'Smartphone': 'category_level',
            'Tablet': 'category_level',
            'iPhone': 'product_level',
            'Galaxy': 'product_level',
            'Pixel': 'product_level',
            'Germany': 'country_level',
            'France': 'country_level',
            'Berlin': 'city_level',
            'Munich': 'city_level',
            'Nuremberg': 'city_level',
            'Nurmberg': 'city_level',  # Common typo
            'Paris': 'city_level',
            'Marseille': 'city_level',
            'Bavaria': 'state_level',
            'Hamburg': 'state_level',
            'Ile-de-France': 'state_level',
            'Provence': 'state_level'
        }
        
        # First check for common typos and variations (case insensitive)
        value_variations = {
            'nuremberg': ('Nuremberg', 'city_level'),
            'nurmberg': ('Nuremberg', 'city_level'),
            'berlin': ('Berlin', 'city_level'),
            'munich': ('Munich', 'city_level'),
            'paris': ('Paris', 'city_level'),
            'germany': ('Germany', 'country_level'),
            'france': ('France', 'country_level'),
            'smartphone': ('Smartphone', 'category_level'),
            'iphone': ('iPhone', 'product_level'),
            'galaxy': ('Galaxy', 'product_level'),
            'tablet': ('Tablet', 'category_level')
        }
        
        for variation, (correct_value, level) in value_variations.items():
            if variation in query:
                return {
                    'level': level,
                    'value': correct_value
                }
        
        # Then check for exact matches in common_values
        for value, level in common_values.items():
            if value.lower() in query:
                return {
                    'level': level,
                    'value': value
                }
        
        # If no specific value found, try to infer from context
        for level, pattern in self.dimension_patterns.items():
            if re.search(pattern, query):
                # Try to extract a value after the dimension word
                match = re.search(f"{pattern}\\s+([A-Za-z-]+)", query)
                if match:
                    return {
                        'level': level,
                        'value': match.group(1).title()
                    }
        
        return None
    
    def get_supported_queries(self) -> List[str]:
        """Get examples of supported queries"""
        return [
            "Why is revenue declining for Smartphone?",
            "What caused the anomaly in customer count for iPhone?",
            "Analyze performance issues with ARPU for Galaxy",
            "Why is AOV anomalous for Nuremberg?",
            "What's wrong with orders for Germany?",
            "Analyze revenue problems for Berlin",
            "Why are customers declining for Tablet?",
            "What caused the anomaly in AOV for Munich?"
        ]

def parse_natural_language_query(query: str) -> Optional[Dict]:
    """
    Parse a natural language query for anomaly analysis
    
    Args:
        query: Natural language query string
        
    Returns:
        Dictionary with parsed parameters or None if parsing fails
    """
    parser = QueryParser()
    return parser.parse_query(query)
