import re
from typing import Dict, Any

class QueryProcessor:
    """Process and classify user queries"""
    
    def __init__(self, metadata_manager):
        self.metadata_manager = metadata_manager
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a user query and extract information"""
        query_lower = query.lower()
        
        # Initialize result
        result = {
            'query_type': 'INFO_RETRIEVAL',
            'target_kpi': None,
            'target_level': None,
            'target_value': None
        }
        
        # Check for graph statistics queries
        if any(word in query_lower for word in ['graph', 'statistics', 'stats', 'system info', 'display system']):
            result['query_type'] = 'GRAPH_STATS'
            return result
        
        # Check for root cause queries
        if any(word in query_lower for word in ['why', 'cause', 'reason', 'declining', 'decreasing', 'dropping', 'falling', 'what caused', 'what\'s wrong']):
            result['query_type'] = 'ROOT_CAUSE'
        
        # Check for anomaly queries
        if any(word in query_lower for word in ['anomaly', 'anomalous', 'unusual', 'strange', 'is anomalous', 'check if', 'is declining']):
            result['query_type'] = 'ANOMALY_CHECK'
        
        # Check for information retrieval queries
        if any(word in query_lower for word in ['show me', 'get', 'display', 'information about', 'data for']):
            result['query_type'] = 'INFO_RETRIEVAL'
        
        # Extract KPI
        for kpi in self.metadata_manager.metadata.kpis:
            if kpi.name.lower() in query_lower or kpi.display_name.lower() in query_lower:
                result['target_kpi'] = kpi.name
                break
        
        # If no KPI found, try to infer from common terms
        if not result['target_kpi']:
            if 'revenue' in query_lower:
                result['target_kpi'] = 'total_revenue'
            elif 'order' in query_lower:
                result['target_kpi'] = 'num_orders'
            elif 'customer' in query_lower:
                result['target_kpi'] = 'num_customers'
            elif 'aov' in query_lower or 'average order value' in query_lower:
                result['target_kpi'] = 'aov'
            elif 'arpu' in query_lower or 'average revenue per user' in query_lower:
                result['target_kpi'] = 'arpu'
        
        # Extract dimension value
        # Look for common dimension values (hybrid hierarchies first to avoid conflicts)
        common_values = [
            # Hybrid hierarchies (MUST BE FIRST to avoid conflicts)
            'germany*smartphone', 'germany*tablet', 'france*smartphone', 'france*tablet',
            'germany*galaxy', 'germany*iphone', 'france*galaxy', 'france*iphone',
            'bavaria*galaxy', 'bavaria*iphone', 'berlin*galaxy', 'berlin*iphone',
            'ile-de-france*galaxy', 'ile-de-france*iphone', 'provence*galaxy', 'provence*iphone',
            # Cities
            'berlin', 'munich', 'paris', 'marseille', 'nuremberg',
            # Countries
            'germany', 'france',
            # Categories
            'smartphone', 'tablet',
            # Products
            'galaxy', 'iphone', 'pixel'
        ]
        
        for value in common_values:
            if value in query_lower:
                # Handle hybrid hierarchies specially
                if '*' in value:
                    result['target_value'] = value.replace('*', '*').title()
                else:
                    result['target_value'] = value.title()
                break
        
        # Determine level based on value
        if result['target_value']:
            if result['target_value'] in ['Germany', 'France']:
                result['target_level'] = 'country_level'
            elif result['target_value'] in ['Berlin', 'Munich', 'Paris', 'Marseille', 'Nuremberg']:
                result['target_level'] = 'city_level'
            elif result['target_value'] in ['Smartphone', 'Tablet']:
                result['target_level'] = 'category_level'
            elif result['target_value'] in ['Galaxy', 'iPhone', 'Pixel']:
                result['target_level'] = 'product_level'
            # Hybrid hierarchy levels
            elif '*' in result['target_value']:
                if result['target_value'].startswith(('Germany*', 'France*')):
                    if 'Category' in result['target_value'] or 'Smartphone' in result['target_value'] or 'Tablet' in result['target_value']:
                        result['target_level'] = 'Country*Category'
                    elif 'Galaxy' in result['target_value'] or 'iPhone' in result['target_value']:
                        result['target_level'] = 'Country*Product'
                elif result['target_value'].startswith(('Bavaria*', 'Berlin*', 'Ile-de-France*', 'Provence*')):
                    result['target_level'] = 'State*Product'
                elif result['target_value'].startswith(('Berlin*', 'Munich*', 'Nuremberg*', 'Paris*', 'Marseille*')):
                    result['target_level'] = 'City*Product'
        
        return result
