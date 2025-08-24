#!/usr/bin/env python3
"""
Comprehensive Graph Builder
Constructs a graph with dual linkage for causality and dimension hierarchy
"""

import json
import os
from typing import Dict, List, Any, Tuple
from collections import defaultdict

class ComprehensiveGraphBuilder:
    def __init__(self):
        # Define causal relationships from the table
        self.causal_relationships = [
            ('num_customers', 'num_orders'),
            ('num_orders', 'total_revenue'),
            ('aov', 'total_revenue'),
            ('total_revenue', 'arpu'),
            ('num_customers', 'arpu'),
            ('total_revenue', 'aov'),
            ('num_orders', 'aov')
        ]
        
        # Define dimension hierarchy
        self.dimension_hierarchy = {
            'country': ['state', 'city'],
            'category': ['product'],
            'state': ['city'],
            'product': []  # Product is the lowest level
        }
        
        # Sample data structure
        self.sample_data = {
            'countries': ['Germany', 'France', 'Italy'],
            'states': {
                'Germany': ['Berlin', 'Bavaria', 'Hamburg'],
                'France': ['Paris', 'Lyon', 'Marseille'],
                'Italy': ['Rome', 'Milan', 'Naples']
            },
            'cities': {
                'Berlin': ['Berlin City'],
                'Bavaria': ['Munich', 'Nuremberg'],
                'Hamburg': ['Hamburg City'],
                'Paris': ['Paris City'],
                'Lyon': ['Lyon City'],
                'Marseille': ['Marseille City'],
                'Rome': ['Rome City'],
                'Milan': ['Milan City'],
                'Naples': ['Naples City']
            },
            'categories': ['Smartphone', 'Laptop', 'Tablet'],
            'products': {
                'Smartphone': ['iPhone', 'Galaxy', 'Pixel'],
                'Laptop': ['MacBook', 'ThinkPad', 'Dell'],
                'Tablet': ['iPad', 'Galaxy Tab', 'Surface']
            },
            'kpis': ['num_customers', 'num_orders', 'total_revenue', 'arpu', 'aov'],
            'time_periods': ['2024-01-01', '2024-01-08', '2024-01-15', '2024-01-22', '2024-01-29']
        }
    
    def generate_node_id(self, kpi: str, level: str, value: str) -> str:
        """Generate unique node ID"""
        return f"{kpi}_{level}_{value}".replace(' ', '_').lower()
    
    def create_node(self, kpi: str, level: str, value: str, kpi_values: List[float], 
                   time_periods: List[str], anomaly_scores: List[int] = None) -> Dict:
        """Create a node with the specified structure"""
        if anomaly_scores is None:
            anomaly_scores = [1] * len(kpi_values)  # Default to anomalous
        
        return {
            "id": self.generate_node_id(kpi, level, value),
            "label": "kpi_node",
            "properties": {
                "kpi": kpi,
                "level": level,
                "value": value,
                "time": time_periods,
                "kpi_value": kpi_values,
                "anomaly": anomaly_scores
            }
        }
    
    def create_causal_edges(self, nodes: List[Dict]) -> List[Dict]:
        """Create edges for causal relationships at the same dimension level"""
        edges = []
        
        # Group nodes by level and value
        nodes_by_location = defaultdict(list)
        for node in nodes:
            level = node['properties']['level']
            value = node['properties']['value']
            key = f"{level}_{value}"
            nodes_by_location[key].append(node)
        
        # Create causal edges for each location
        for location_key, location_nodes in nodes_by_location.items():
            # Create edges based on causal relationships
            for cause_kpi, effect_kpi in self.causal_relationships:
                cause_node = next((n for n in location_nodes if n['properties']['kpi'] == cause_kpi), None)
                effect_node = next((n for n in location_nodes if n['properties']['kpi'] == effect_kpi), None)
                
                if cause_node and effect_node:
                    edges.append({
                        "outV": cause_node['id'],
                        "inV": effect_node['id'],
                        "label": "causal_relationship"
                    })
        
        return edges
    
    def create_hierarchical_edges(self, nodes: List[Dict]) -> List[Dict]:
        """Create edges for dimension hierarchy (parent-child relationships)"""
        edges = []
        
        # Group nodes by KPI
        nodes_by_kpi = defaultdict(list)
        for node in nodes:
            kpi = node['properties']['kpi']
            nodes_by_kpi[kpi].append(node)
        
        # Create hierarchical edges for each KPI
        for kpi, kpi_nodes in nodes_by_kpi.items():
            # Group by level
            nodes_by_level = defaultdict(list)
            for node in kpi_nodes:
                level = node['properties']['level']
                nodes_by_level[level].append(node)
            
            # Create parent-child relationships
            for parent_level, child_levels in self.dimension_hierarchy.items():
                parent_level_key = f"{parent_level}_level"
                if parent_level_key in nodes_by_level:
                    parent_nodes = nodes_by_level[parent_level_key]
                    
                    for child_level in child_levels:
                        child_level_key = f"{child_level}_level"
                        if child_level_key in nodes_by_level:
                            child_nodes = nodes_by_level[child_level_key]
                            
                            # Create edges based on hierarchy
                            for parent_node in parent_nodes:
                                parent_value = parent_node['properties']['value']
                                
                                for child_node in child_nodes:
                                    child_value = child_node['properties']['value']
                                    
                                    # Check if child belongs to parent
                                    if self.is_child_of_parent(child_value, parent_value, parent_level, child_level):
                                        edges.append({
                                            "outV": parent_node['id'],
                                            "inV": child_node['id'],
                                            "label": "hierarchical_relationship"
                                        })
        return edges
    
    def is_child_of_parent(self, child_value: str, parent_value: str, parent_level: str, child_level: str) -> bool:
        """Check if child belongs to parent based on hierarchy"""
        if parent_level == 'country':
            if child_level == 'state':
                return child_value in self.sample_data['states'].get(parent_value, [])
            elif child_level == 'city':
                return child_value in self.sample_data['cities'].get(parent_value, [])
        elif parent_level == 'state':
            if child_level == 'city':
                return child_value in self.sample_data['cities'].get(parent_value, [])
        elif parent_level == 'category':
            if child_level == 'product':
                return child_value in self.sample_data['products'].get(parent_value, [])
        
        return False
    
    def generate_sample_kpi_values(self, kpi: str, level: str, value: str) -> List[float]:
        """Generate sample KPI values based on KPI type and level"""
        import random
        
        # Base values for different KPIs
        base_values = {
            'num_customers': {'country': 1000, 'state': 300, 'city': 100, 'category': 500, 'product': 200},
            'num_orders': {'country': 800, 'state': 240, 'city': 80, 'category': 400, 'product': 160},
            'total_revenue': {'country': 50000, 'state': 15000, 'city': 5000, 'category': 25000, 'product': 10000},
            'arpu': {'country': 62.5, 'state': 62.5, 'city': 62.5, 'category': 62.5, 'product': 62.5},
            'aov': {'country': 62.5, 'state': 62.5, 'city': 62.5, 'category': 62.5, 'product': 62.5}
        }
        
        base = base_values.get(kpi, {}).get(level, 100)
        
        # Generate time series with some variation
        values = []
        for i in range(len(self.sample_data['time_periods'])):
            # Add some random variation
            variation = random.uniform(0.8, 1.2)
            values.append(base * variation)
        
        return values
    
    def build_comprehensive_graph(self) -> Dict:
        """Build the comprehensive graph with dual linkage"""
        nodes = []
        
        # Create nodes for all combinations
        for kpi in self.sample_data['kpis']:
            # Country level
            for country in self.sample_data['countries']:
                kpi_values = self.generate_sample_kpi_values(kpi, 'country', country)
                node = self.create_node(kpi, 'country_level', country, kpi_values, self.sample_data['time_periods'])
                nodes.append(node)
            
            # State level
            for country, states in self.sample_data['states'].items():
                for state in states:
                    kpi_values = self.generate_sample_kpi_values(kpi, 'state', state)
                    node = self.create_node(kpi, 'state_level', state, kpi_values, self.sample_data['time_periods'])
                    nodes.append(node)
            
            # City level
            for state, cities in self.sample_data['cities'].items():
                for city in cities:
                    kpi_values = self.generate_sample_kpi_values(kpi, 'city', city)
                    node = self.create_node(kpi, 'city_level', city, kpi_values, self.sample_data['time_periods'])
                    nodes.append(node)
            
            # Category level
            for category in self.sample_data['categories']:
                kpi_values = self.generate_sample_kpi_values(kpi, 'category', category)
                node = self.create_node(kpi, 'category_level', category, kpi_values, self.sample_data['time_periods'])
                nodes.append(node)
            
            # Product level
            for category, products in self.sample_data['products'].items():
                for product in products:
                    kpi_values = self.generate_sample_kpi_values(kpi, 'product', product)
                    node = self.create_node(kpi, 'product_level', product, kpi_values, self.sample_data['time_periods'])
                    nodes.append(node)
        
        # Create edges
        causal_edges = self.create_causal_edges(nodes)
        hierarchical_edges = self.create_hierarchical_edges(nodes)
        
        # Combine all edges
        all_edges = causal_edges + hierarchical_edges
        
        return {
            "vertices": nodes,
            "edges": all_edges
        }
    
    def save_graph(self, graph: Dict, filename: str = None):
        """Save the graph to a JSON file"""
        if filename is None:
            # Default to data directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            filename = os.path.join(current_dir, "..", "..", "data", "comprehensive_graph.json")
        with open(filename, 'w') as f:
            json.dump(graph, f, indent=2)
        print(f"Graph saved to {filename}")
        print(f"Nodes: {len(graph['vertices'])}")
        print(f"Edges: {len(graph['edges'])}")
        print(f"Causal edges: {len([e for e in graph['edges'] if e['label'] == 'causal_relationship'])}")
        print(f"Hierarchical edges: {len([e for e in graph['edges'] if e['label'] == 'hierarchical_relationship'])}")

def main():
    """Build and save the comprehensive graph"""
    builder = ComprehensiveGraphBuilder()
    graph = builder.build_comprehensive_graph()
    builder.save_graph(graph)
    
    # Print some example nodes and edges
    print("\nExample Nodes:")
    for i, node in enumerate(graph['vertices'][:3]):
        print(f"  {i+1}. {node['id']}")
        print(f"     KPI: {node['properties']['kpi']}")
        print(f"     Level: {node['properties']['level']}")
        print(f"     Value: {node['properties']['value']}")
        print()
    
    print("Example Edges:")
    causal_edges = [e for e in graph['edges'] if e['label'] == 'causal_relationship'][:3]
    hierarchical_edges = [e for e in graph['edges'] if e['label'] == 'hierarchical_relationship'][:3]
    
    print("Causal Relationships:")
    for i, edge in enumerate(causal_edges):
        print(f"  {i+1}. {edge['outV']} → {edge['inV']}")
    
    print("\nHierarchical Relationships:")
    for i, edge in enumerate(hierarchical_edges):
        print(f"  {i+1}. {edge['outV']} → {edge['inV']}")

if __name__ == "__main__":
    main()
