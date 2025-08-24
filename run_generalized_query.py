#!/usr/bin/env python3
"""
Generalized Query Runner
Runs queries against the generalized anomaly analysis system
"""

import sys
import os
from pathlib import Path
from typing import Dict

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.analyzers.generalized_analyzer import GeneralizedAnalyzer
from src.core.query_processor import QueryProcessor
from src.core.metadata_manager import MetadataManager
from narrative_generator import NarrativeGenerator

class GeneralizedQueryRunner:
    """Runs queries against the generalized anomaly analysis system"""
    
    def __init__(self):
        self.metadata_manager = MetadataManager("data/system_metadata.json")
        self.query_processor = QueryProcessor(self.metadata_manager)
        self.analyzer = GeneralizedAnalyzer(self.metadata_manager)
        self.narrative_generator = NarrativeGenerator()
    
    def map_to_node_id(self, target_kpi: str, target_level: str, target_value: str) -> str:
        """Map query parameters to the correct node ID format used in the graph"""
        
        # Convert KPI to lowercase for matching
        kpi_lower = target_kpi.lower()
        level_lower = target_level.lower()
        # Preserve original casing for values
        value_original = target_value
        
        # Handle special cases for city values
        if level_lower == "city_level":
            if value_original.lower() == "paris":
                return f"{kpi_lower}_{level_lower}_Paris"
            elif value_original.lower() == "marseille":
                return f"{kpi_lower}_{level_lower}_Marseille"
            elif value_original.lower() == "berlin":
                return f"{kpi_lower}_{level_lower}_Berlin"
            elif value_original.lower() == "munich":
                return f"{kpi_lower}_{level_lower}_Munich"
            elif value_original.lower() == "nuremberg":
                return f"{kpi_lower}_{level_lower}_Nuremberg"
            elif value_original.lower() == "lyon":
                return f"{kpi_lower}_{level_lower}_Lyon"
            elif value_original.lower() == "rome":
                return f"{kpi_lower}_{level_lower}_Rome"
            else:
                return f"{kpi_lower}_{level_lower}_{value_original}"
        
        # Handle state level
        elif level_lower == "state_level":
            if value_original.lower() == "paris":
                return f"{kpi_lower}_{level_lower}_Paris"
            else:
                return f"{kpi_lower}_{level_lower}_{value_original}"
        
        # Handle hybrid hierarchies
        elif "*" in value_original:
            # Keep the original asterisk format for hybrid hierarchies
            if level_lower == "country*category":
                return f"{kpi_lower}_Country*Category_{value_original}"
            elif level_lower == "country*product":
                return f"{kpi_lower}_Country*Product_{value_original}"
            elif level_lower == "state*product":
                return f"{kpi_lower}_State*Product_{value_original}"
            elif level_lower == "city*product":
                return f"{kpi_lower}_City*Product_{value_original}"
            else:
                return f"{kpi_lower}_{level_lower}_{value_original}"
        
        # Default case: preserve original casing
        else:
            return f"{kpi_lower}_{level_lower}_{value_original}"
    
    def process_query(self, query: str) -> Dict:
        """Process a natural language query and determine its type"""
        query = query.lower().strip()
        
        # Extract date from query if present
        target_date = self._extract_date_from_query(query)
        
        # Determine query type
        if any(word in query for word in ['why', 'cause', 'reason', 'decreasing', 'declining', 'dropping']):
            query_type = 'ROOT_CAUSE'
        elif any(word in query for word in ['anomalous', 'anomaly', 'unusual', 'strange']):
            query_type = 'ANOMALY_CHECK'
        elif any(word in query for word in ['statistics', 'stats', 'overview', 'summary']):
            query_type = 'GRAPH_STATS'
        else:
            query_type = 'INFO_RETRIEVAL'
        
        # Extract KPI, level, and value
        query_info = self.query_processor.process_query(query)
        query_info['query_type'] = query_type
        query_info['target_date'] = target_date
        
        return query_info
    
    def _extract_date_from_query(self, query: str) -> str:
        """Extract date from query or return default future date"""
        import re
        from datetime import datetime
        
        # Look for date patterns in the query
        date_patterns = [
            r'(\d{1,2})(?:st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})',
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(\d{1,2})/(\d{1,2})/(\d{4})',
            r'(\d{1,2})-(\d{1,2})-(\d{4})'
        ]
        
        month_map = {
            'jan': '01', 'feb': '02', 'mar': '03', 'apr': '04',
            'may': '05', 'jun': '06', 'jul': '07', 'aug': '08',
            'sep': '09', 'oct': '10', 'nov': '11', 'dec': '12'
        }
        
        for pattern in date_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                if 'st|nd|rd|th' in pattern:
                    # Format: "1st Sept 2025"
                    day, month, year = match.groups()
                    month_num = month_map.get(month.lower()[:3], '01')
                    return f"{year}-{month_num.zfill(2)}-{day.zfill(2)}"
                else:
                    # Format: "2025-09-01" or "01/09/2025"
                    if len(match.groups()) == 3:
                        if len(match.group(1)) == 4:  # YYYY-MM-DD
                            return f"{match.group(1)}-{match.group(2).zfill(2)}-{match.group(3).zfill(2)}"
                        else:  # MM/DD/YYYY or DD-MM-YYYY
                            return f"{match.group(3)}-{match.group(1).zfill(2)}-{match.group(2).zfill(2)}"
        
        # If no date found, check if it's a future query
        future_indicators = ['will', 'would', 'future', 'predict', 'forecast', '2025', '2024']
        if any(indicator in query for indicator in future_indicators):
            # Default to a future date (1st Sept 2025)
            return "2025-09-01"
        
        # Default to current analysis date
        return "2024-01-15"
    
    def run_query(self, query: str):
        """Run a query and display results"""
        print(f"🔍 Processing query: {query}")
        
        # Process the query
        query_info = self.process_query(query)
        print(f"Query processed successfully!")
        print(f"Query Type: {query_info['query_type']}")
        print(f"Target KPI: {query_info['target_kpi']}")
        print(f"Target Level: {query_info['target_level']}")
        print(f"Target Value: {query_info['target_value']}")
        print(f"Target Date: {query_info.get('target_date', '2024-01-15')}")
        print()
        
        # Route to appropriate handler
        if query_info['query_type'] == 'ROOT_CAUSE':
            self.print_root_cause_results(query_info)
        elif query_info['query_type'] == 'ANOMALY_CHECK':
            self.print_anomaly_check_results(query_info)
        elif query_info['query_type'] == 'INFO_RETRIEVAL':
            self.print_info_retrieval_results(query_info)
        elif query_info['query_type'] == 'GRAPH_STATS':
            self.print_graph_statistics()
        else:
            print("❌ Unknown query type")
    
    def print_root_cause_results(self, query_info):
        """Print root cause analysis results"""
        target_kpi = query_info.get('target_kpi', 'total_revenue')
        target_level = query_info.get('target_level')
        target_value = query_info.get('target_value')
        
        if not all([target_level, target_value]):
            print("❌ ERROR: Could not determine target for root cause analysis")
            return
            
        # Use the mapping function to get correct node ID
        target_node_id = self.map_to_node_id(target_kpi, target_level, target_value)
        print(f"Looking for node: {target_node_id}")
        
        # Get node information
        node_info = self.analyzer.get_node_info(target_node_id)
        if not node_info:
            print(f"❌ ERROR: Node {target_node_id} not found")
            return
        
        # Run root cause analysis with date-specific analysis
        target_date = query_info.get('target_date', '2024-01-15')
        result = self.analyzer.find_root_causes_with_hop_logic(target_node_id, target_date)
        
        # Show traversal results
        final_root_causes = result.get('final_root_causes', [])
        intermediate_root_causes = result.get('intermediate_root_causes', [])
        
        print(f"\n🎯 ROOT CAUSE ANALYSIS RESULTS:")
        print(f"   Final Root Causes Found: {len(final_root_causes)}")
        print(f"   Intermediate Root Causes Found: {len(intermediate_root_causes)}")
        
        if final_root_causes:
            print(f"\n📋 FINAL ROOT CAUSES:")
            for i, cause in enumerate(final_root_causes[:10]):  # Show top 10
                if 'properties' in cause:
                    props = cause['properties']
                    kpi = props.get('kpi', 'unknown')
                    value = props.get('value', 'unknown')
                    current = props.get('current_value', 0)
                    avg = props.get('historical_average', 0)
                    if avg != 0:
                        change = ((current - avg) / avg) * 100
                        print(f"   {i+1}. {kpi} in {value}: {change:+.1f}% change (Current: {current:.2f}, Avg: {avg:.2f})")
        
        if intermediate_root_causes:
            print(f"\n📋 INTERMEDIATE ROOT CAUSES:")
            for i, cause in enumerate(intermediate_root_causes[:5]):  # Show top 5
                if 'properties' in cause:
                    props = cause['properties']
                    kpi = props.get('kpi', 'unknown')
                    value = props.get('value', 'unknown')
                    current = props.get('current_value', 0)
                    avg = props.get('historical_average', 0)
                    if avg != 0:
                        change = ((current - avg) / avg) * 100
                        print(f"   {i+1}. {kpi} in {value}: {change:+.1f}% change (Current: {current:.2f}, Avg: {avg:.2f})")
        
        # Generate LLM narrative
        query = f"Why {query_info.get('target_kpi', 'revenue')} of {query_info.get('target_value', 'target')} is decreasing?"
        narrative = self.narrative_generator.generate_narrative(query, result, 'ROOT_CAUSE')
        print(f"\n💡 BUSINESS INSIGHTS:")
        print(narrative)
    
    def print_anomaly_check_results(self, query_info):
        """Print anomaly check results"""
        target_kpi = query_info.get('target_kpi', 'total_revenue')
        target_level = query_info.get('target_level')
        target_value = query_info.get('target_value')
        
        if not all([target_level, target_value]):
            print("❌ ERROR: Could not determine target for anomaly check")
            return
            
        # Use the mapping function to get correct node ID
        target_node_id = self.map_to_node_id(target_kpi, target_level, target_value)
        print(f"Looking for node: {target_node_id}")
        
        # Get node information with date-specific analysis
        target_date = query_info.get('target_date', '2024-01-15')
        
        # Temporarily set the target date for the analyzer
        self.analyzer.target_date = target_date
        
        node_info = self.analyzer.get_node_info(target_node_id)
        if not node_info:
            print(f"❌ ERROR: Node {target_node_id} not found")
            return
            
        props = node_info['properties']
        current_val = props.get('current_value', 'N/A')
        hist_avg = props.get('historical_average', 'N/A')
        is_anomalous = props.get('is_anomalous', False)
        
        # Prepare results for LLM narrative
        results = {
            'is_anomalous': is_anomalous,
            'current_value': current_val if isinstance(current_val, (int, float)) else 0,
            'historical_average': hist_avg if isinstance(hist_avg, (int, float)) else 0,
            'percentage_change': ((current_val - hist_avg) / hist_avg * 100) if isinstance(current_val, (int, float)) and isinstance(hist_avg, (int, float)) and hist_avg != 0 else 0
        }
        
        # Generate LLM narrative
        query = f"Is {query_info.get('target_kpi', 'revenue')} of {query_info.get('target_value', 'target')} anomalous?"
        narrative = self.narrative_generator.generate_narrative(query, results, 'ANOMALY_CHECK')
        print(narrative)
        
    def print_info_retrieval_results(self, query_info):
        """Print information retrieval results"""
        target_kpi = query_info.get('target_kpi', 'total_revenue')
        target_level = query_info.get('target_level')
        target_value = query_info.get('target_value')
        
        if not all([target_level, target_value]):
            print("❌ ERROR: Could not determine target for information retrieval")
            return
            
        # Use the mapping function to get correct node ID
        target_node_id = self.map_to_node_id(target_kpi, target_level, target_value)
        print(f"Looking for node: {target_node_id}")
        
        # Get node information with date-specific analysis
        target_date = query_info.get('target_date', '2024-01-15')
        
        # Temporarily set the target date for the analyzer
        self.analyzer.target_date = target_date
        
        node_info = self.analyzer.get_node_info(target_node_id)
        if not node_info:
            print(f"❌ ERROR: Node {target_node_id} not found")
            
            # Debug: Check what nodes are available
            print(f"🔍 Debug: Checking available nodes...")
            available_nodes = []
            for node in self.analyzer.graph.get('nodes', []):
                node_id_lower = node.get('id', '').lower()
                if 'total_revenue' in node_id_lower and 'germany' in node_id_lower:
                    available_nodes.append(node.get('id'))
            
            if available_nodes:
                print(f"   Found similar nodes:")
                for node_id in available_nodes:
                    print(f"      - {node_id}")
            else:
                print(f"   No similar nodes found")
            return
            
        props = node_info['properties']
        
        # Prepare results for LLM narrative
        results = {
            'target_node': node_info,
            'neighbors': {
                'outgoing': [],
                'incoming': []
            }
        }
        
        # Get neighbors (both incoming and outgoing)
        outgoing_neighbors = self.analyzer.get_neighbors(target_node_id, 'out', 'causal_relationship')
        incoming_neighbors = self.analyzer.get_neighbors(target_node_id, 'in', 'causal_relationship')
        
        # Process outgoing neighbors
        for neighbor in outgoing_neighbors:
            neighbor_node = self.analyzer.get_node_info(neighbor['target'])
            if neighbor_node:
                results['neighbors']['outgoing'].append({
                    'info': neighbor_node['properties']
                })
        
        # Process incoming neighbors
        for neighbor in incoming_neighbors:
            neighbor_node = self.analyzer.get_node_info(neighbor['source'])
            if neighbor_node:
                results['neighbors']['incoming'].append({
                    'info': neighbor_node['properties']
                })
        
        # Generate LLM narrative
        query = f"What is the current {query_info.get('target_kpi', 'revenue')} of {query_info.get('target_value', 'target')}?"
        narrative = self.narrative_generator.generate_narrative(query, results, 'INFO_RETRIEVAL')
        print(narrative)
        
    def print_graph_statistics(self):
        """Print graph statistics with LLM narrative"""
        try:
            stats = self.analyzer.get_graph_statistics()
            
            # Generate LLM narrative
            results = {'graph_statistics': stats}
            narrative = self.narrative_generator.generate_narrative("Show me graph statistics", results, 'GRAPH_STATS')
            print(narrative)
            
            if 'nodes_by_level' in stats:
                print("📈 NODES BY LEVEL:")
                for level, count in stats['nodes_by_level'].items():
                    print(f"  {level}: {count} nodes")
            
            if 'edges_by_type' in stats:
                print("\n🔗 EDGES BY TYPE:")
                for edge_type, count in stats['edges_by_type'].items():
                    print(f"  {edge_type}: {count} edges")
                    
        except Exception as e:
            print(f"❌ Error getting graph statistics: {e}")

def main():
    """Main function to run queries"""
    if len(sys.argv) < 2:
        print("Usage: python run_generalized_query.py \"your query here\"")
        print("\nExample queries:")
        print("  python run_generalized_query.py \"Why revenue of Paris is decreasing?\"")
        print("  python run_generalized_query.py \"What is the current revenue of Germany?\"")
        print("  python run_generalized_query.py \"Is revenue of Berlin anomalous?\"")
        print("  python run_generalized_query.py \"Show me graph statistics\"")
        return
    
    query = sys.argv[1]
    runner = GeneralizedQueryRunner()
    runner.run_query(query)

if __name__ == "__main__":
    main()
