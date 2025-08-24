from typing import Dict, List, Optional, Any
from .query_classifier import QueryClassifier, QueryType
from .query_parser import parse_natural_language_query
from .llm_narrative_generator import LLMNarrativeGenerator
import json

class MultiQueryHandler:
    """Handles different types of queries with appropriate responses"""
    
    def __init__(self, graph_data: Dict, metadata_manager, data_loader=None, llm_provider: str = "mock"):
        self.graph_data = graph_data
        self.metadata_manager = metadata_manager
        self.data_loader = data_loader
        self.query_classifier = QueryClassifier()
        self.narrative_generator = LLMNarrativeGenerator(llm_provider=llm_provider)
    
    def handle_query(self, query: str) -> Dict:
        """Main entry point to handle any type of query"""
        # Parse the query to extract KPI and dimension info
        parsed_query = parse_natural_language_query(query)
        if not parsed_query:
            return {
                'success': False,
                'error': 'Could not parse query. Please use a supported format.',
                'suggestions': self._get_general_suggestions()
            }
        
        # Classify the query type
        intent = self.query_classifier.get_query_intent(query)
        query_type = intent['type']
        
        # Route to appropriate handler
        if query_type == QueryType.ROOT_CAUSE:
            return self._handle_root_cause_query(parsed_query, query)
        elif query_type == QueryType.ANOMALY_CHECK:
            return self._handle_anomaly_check_query(parsed_query, query)
        elif query_type == QueryType.INFO_RETRIEVAL:
            return self._handle_info_retrieval_query(parsed_query, query)
        elif query_type == QueryType.COMPARISON:
            return self._handle_comparison_query(parsed_query, query)
        elif query_type == QueryType.TREND_ANALYSIS:
            return self._handle_trend_analysis_query(parsed_query, query)
        else:
            return self._handle_info_retrieval_query(parsed_query, query)  # Default fallback
    
    def _handle_root_cause_query(self, parsed_query: Dict, original_query: str) -> Dict:
        """Handle root cause analysis queries"""
        # This would integrate with the existing root cause analysis
        # For now, return a placeholder
        return {
            'success': True,
            'type': 'root_cause',
            'message': f"🔍 Root cause analysis for {parsed_query['kpi']} at {parsed_query['level']} for {parsed_query['value']}",
            'data': {
                'kpi': parsed_query['kpi'],
                'level': parsed_query['level'],
                'value': parsed_query['value'],
                'analysis_type': 'root_cause'
            },
            'narrative': f"Performing root cause analysis to identify why {parsed_query['kpi']} is experiencing issues for {parsed_query['value']} at {parsed_query['level']} level."
        }
    
    def _handle_anomaly_check_query(self, parsed_query: Dict, original_query: str) -> Dict:
        """Handle anomaly detection queries"""
        # Find the node in the graph
        node = self._find_node(parsed_query['kpi'], parsed_query['level'], parsed_query['value'])
        
        if not node:
            return {
                'success': False,
                'error': f"Could not find data for {parsed_query['kpi']} at {parsed_query['level']} for {parsed_query['value']}",
                'suggestions': self._get_suggestions_for_level(parsed_query['level'])
            }
        
        # Check if anomalous
        is_anomalous = node.get('anomaly_stats', {}).get('is_anomalous', False)
        current_value = node.get('properties', {}).get('current_value', 0)
        historical_average = node.get('properties', {}).get('historical_average', 0)
        current_date = node.get('properties', {}).get('current_date', 'Unknown')
        anomaly_percentage = node.get('anomaly_stats', {}).get('current_anomaly_percentage', 0)
        
        # Generate narrative
        narrative = self.narrative_generator.generate_anomaly_check_narrative({
            'kpi': parsed_query['kpi'],
            'level': parsed_query['level'],
            'value': parsed_query['value'],
            'is_anomalous': is_anomalous,
            'current_value': current_value,
            'historical_average': historical_average,
            'current_date': current_date,
            'anomaly_percentage': anomaly_percentage
        })
        
        return {
            'success': True,
            'type': 'anomaly_check',
            'is_anomalous': is_anomalous,
            'data': {
                'kpi': parsed_query['kpi'],
                'level': parsed_query['level'],
                'value': parsed_query['value'],
                'current_value': current_value,
                'historical_average': historical_average,
                'current_date': current_date,
                'anomaly_percentage': anomaly_percentage
            },
            'narrative': narrative
        }
    
    def _handle_info_retrieval_query(self, parsed_query: Dict, original_query: str) -> Dict:
        """Handle general information retrieval queries"""
        # Find the node in the graph
        node = self._find_node(parsed_query['kpi'], parsed_query['level'], parsed_query['value'])
        
        if not node:
            return {
                'success': False,
                'error': f"Could not find data for {parsed_query['kpi']} at {parsed_query['level']} for {parsed_query['value']}",
                'suggestions': self._get_suggestions_for_level(parsed_query['level'])
            }
        
        # Extract relevant information
        properties = node.get('properties', {})
        anomaly_stats = node.get('anomaly_stats', {})
        
        # Generate narrative
        narrative = self.narrative_generator.generate_info_retrieval_narrative({
            'kpi': parsed_query['kpi'],
            'level': parsed_query['level'],
            'value': parsed_query['value'],
            'current_value': properties.get('current_value', 0),
            'historical_average': properties.get('historical_average', 0),
            'current_date': properties.get('current_date', 'Unknown'),
            'is_anomalous': anomaly_stats.get('is_anomalous', False),
            'anomaly_percentage': anomaly_stats.get('current_anomaly_percentage', 0)
        })
        
        return {
            'success': True,
            'type': 'info_retrieval',
            'data': {
                'kpi': parsed_query['kpi'],
                'level': parsed_query['level'],
                'value': parsed_query['value'],
                'current_value': properties.get('current_value', 0),
                'historical_average': properties.get('historical_average', 0),
                'current_date': properties.get('current_date', 'Unknown'),
                'is_anomalous': anomaly_stats.get('is_anomalous', False),
                'anomaly_percentage': anomaly_stats.get('current_anomaly_percentage', 0),
                'kpi_values': properties.get('kpi_values', []),
                'time_periods': properties.get('time', [])
            },
            'narrative': narrative
        }
    
    def _handle_comparison_query(self, parsed_query: Dict, original_query: str) -> Dict:
        """Handle comparison queries"""
        # This would implement comparison logic
        return {
            'success': True,
            'type': 'comparison',
            'message': f"📊 Comparison analysis for {parsed_query['kpi']}",
            'data': {
                'kpi': parsed_query['kpi'],
                'level': parsed_query['level'],
                'value': parsed_query['value'],
                'analysis_type': 'comparison'
            },
            'narrative': f"Comparing {parsed_query['kpi']} metrics across different dimensions and time periods."
        }
    
    def _handle_trend_analysis_query(self, parsed_query: Dict, original_query: str) -> Dict:
        """Handle trend analysis queries"""
        # This would implement trend analysis logic
        return {
            'success': True,
            'type': 'trend_analysis',
            'message': f"📈 Trend analysis for {parsed_query['kpi']} at {parsed_query['level']} for {parsed_query['value']}",
            'data': {
                'kpi': parsed_query['kpi'],
                'level': parsed_query['level'],
                'value': parsed_query['value'],
                'analysis_type': 'trend_analysis'
            },
            'narrative': f"Analyzing historical trends and patterns for {parsed_query['kpi']} over time."
        }
    
    def _find_node(self, kpi: str, level: str, value: str) -> Optional[Dict]:
        """Find a specific node in the graph data"""
        for vertex in self.graph_data.get('vertices', []):
            properties = vertex.get('properties', {})
            if (properties.get('kpi') == kpi and 
                properties.get('level') == level and 
                properties.get('value') == value):
                return vertex
        return None
    
    def _get_suggestions_for_level(self, level: str) -> List[str]:
        """Get suggestions for a specific dimension level"""
        suggestions = {
            'city_level': [
                "Try: Berlin, Munich, Nuremberg, Paris, Marseille",
                "Example: 'What's the AOV for Berlin?'"
            ],
            'country_level': [
                "Try: Germany, France",
                "Example: 'Show me revenue for Germany'"
            ],
            'category_level': [
                "Try: Smartphone, Tablet",
                "Example: 'Get customer count for Smartphone'"
            ],
            'product_level': [
                "Try: iPhone, Galaxy, Pixel",
                "Example: 'Is ARPU anomalous for iPhone?'"
            ],
            'state_level': [
                "Try: Bavaria, Hamburg, Ile-de-France, Provence",
                "Example: 'Check orders for Bavaria'"
            ]
        }
        return suggestions.get(level, ["Try specifying a different dimension or value"])
    
    def _get_general_suggestions(self) -> List[str]:
        """Get general query suggestions"""
        return [
            "Try: 'What's the current AOV for Berlin?'",
            "Try: 'Is revenue anomalous for Smartphone?'",
            "Try: 'Why is customer count declining for iPhone?'",
            "Try: 'Show me revenue data for Germany'",
            "Try: 'Compare AOV between Berlin and Munich'"
        ]
