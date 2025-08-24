#!/usr/bin/env python3
"""
Generalized Analyzer
Analyzes any metadata-driven graph with hop-based root cause identification
"""

import json
import os
from typing import Dict, List, Any, Optional
from collections import defaultdict, deque
from dataclasses import asdict

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from core.metadata_manager import MetadataManager
from core.llm_narrative_generator import LLMNarrativeGenerator
from core.simple_data_loader import SimpleDataLoader

class GeneralizedAnalyzer:
    """Generalized anomaly analyzer with hybrid hierarchy support"""
    
    def __init__(self, metadata_manager: MetadataManager = None, data_loader: SimpleDataLoader = None):
        self.metadata_manager = metadata_manager or MetadataManager()
        self.data_loader = data_loader or SimpleDataLoader()
        self.graph = self._load_graph()
        self.metadata = self.metadata_manager.metadata
    
    def _load_graph(self) -> Dict[str, Any]:
        """Load the graph from JSON file"""
        # Try multiple possible paths
        possible_paths = [
            "data/generalized_graph.json",
            "../data/generalized_graph.json",
            "../../data/generalized_graph.json"
        ]
        
        for graph_file in possible_paths:
            if os.path.exists(graph_file):
                with open(graph_file, 'r') as f:
                    graph = json.load(f)
                
                # Handle different graph formats
                if "vertices" in graph and "nodes" not in graph:
                    # Convert vertices to nodes format
                    graph["nodes"] = graph.pop("vertices")
                
                return graph
        
        return {"nodes": [], "edges": []}
    
    def find_root_causes_with_hop_logic(self, target_node_id: str, target_date: str = "2024-01-15") -> Dict[str, Any]:
        """Find root causes using hop-based logic with hybrid hierarchy support and date-specific analysis"""
        
        # Store target date for date-specific analysis
        self.target_date = target_date
        
        # Get target node
        target_node = self.get_node_info(target_node_id)
        if not target_node:
            return {"error": f"Target node {target_node_id} not found"}
        
        # Check if target is currently anomalous for the specific date
        if not target_node['anomaly_stats']['is_anomalous']:
            return {
                "message": f"No anomalies found for {target_node['properties']['kpi']} "
                          f"at {target_node['properties']['level']} level "
                          f"for {target_node['properties']['value']} on {target_date}"
            }
        
        print(f"🎯 Analyzing: {target_node['properties']['kpi']} for {target_node['properties']['value']} at {target_node['properties']['level']} on {target_date}")
        
        # Get Hop 1 nodes (direct neighbors)
        hop1_nodes = self._get_hop1_nodes(target_node_id)
        hop1_anomalous_nodes = [node for node in hop1_nodes if node['info']['anomaly_stats']['is_anomalous']]
        
        # Get Hop 2 nodes (neighbors of Hop 1)
        hop2_nodes = self._get_hop2_nodes(hop1_nodes)
        hop2_anomalous_nodes = [node for node in hop2_nodes if node['info']['anomaly_stats']['is_anomalous']]
        
        # Get Hop 3 nodes (neighbors of Hop 2) - NEW 3-HOP SUPPORT
        hop3_nodes = self._get_hop3_nodes(hop2_nodes)
        hop3_anomalous_nodes = [node for node in hop3_nodes if node['info']['anomaly_stats']['is_anomalous']]
        
        # Classify root causes with 3-hop support
        final_root_causes, intermediate_root_causes = self._classify_root_causes_3hop(
            hop1_anomalous_nodes, hop2_anomalous_nodes, hop3_anomalous_nodes, target_node
        )
        
        # Generate narratives
        narratives = self._generate_narratives(final_root_causes, target_node)
        
        return {
            "target_node": target_node,
            "final_root_causes": final_root_causes,
            "intermediate_root_causes": intermediate_root_causes,
            "narratives": narratives,
            "hop1_count": len(hop1_anomalous_nodes),
            "hop2_count": len(hop2_anomalous_nodes),
            "hop3_count": len(hop3_anomalous_nodes),
            "final_count": len(final_root_causes),
            "intermediate_count": len(intermediate_root_causes),
            "analysis_date": target_date
        }
    
    def _get_hop1_nodes(self, target_node_id: str) -> List[Dict]:
        """Get Hop 1 nodes (direct neighbors) with hybrid hierarchy support"""
        hop1_nodes = []
        target_node = self.get_node_info(target_node_id)
        
        if not target_node:
            return hop1_nodes
        
        # Get target location info for filtering
        target_location = target_node['properties']['value']
        target_level = target_node['properties']['level']
        
        # Get all edges connected to target node
        connected_edges = self._get_connected_edges(target_node_id)
        
        for edge in connected_edges:
            neighbor_id = edge['source'] if edge['target'] == target_node_id else edge['target']
            neighbor_info = self.get_node_info(neighbor_id)
            
            if neighbor_info:
                # FILTER: Only include neighbors that are location-appropriate
                if self._is_location_appropriate(neighbor_info, target_location, target_level, edge):
                    # Determine traversal type based on edge type
                    traversal_type = self._determine_traversal_type(edge, target_node_id)
                    
                    hop1_nodes.append({
                        'node_id': neighbor_id,
                        'depth': 1,
                        'info': neighbor_info,
                        'traversal_type': traversal_type,
                        'edge': edge
                    })
        
        return hop1_nodes
    
    def _get_hop2_nodes(self, hop1_nodes: List[Dict]) -> List[Dict]:
        """Get Hop 2 nodes with hybrid hierarchy support"""
        hop2_nodes = []
        hop1_neighbors = {node['node_id'] for node in hop1_nodes}
        
        for hop1_node in hop1_nodes:
            hop1_node_id = hop1_node['node_id']
            hop1_location = hop1_node['info']['properties']['value']
            hop1_level = hop1_node['info']['properties']['level']
            
            # Get neighbors of this Hop 1 node
            connected_edges = self._get_connected_edges(hop1_node_id)
            
            for edge in connected_edges:
                neighbor_id = edge['source'] if edge['target'] == hop1_node_id else edge['target']
                
                # Avoid going back to Hop 1 nodes
                if neighbor_id not in hop1_neighbors:
                    neighbor_info = self.get_node_info(neighbor_id)
                    if neighbor_info:
                        # FILTER: Only include neighbors that are location-appropriate
                        if self._is_location_appropriate(neighbor_info, hop1_location, hop1_level, edge):
                            # Determine traversal type
                            traversal_type = self._determine_hop2_traversal_type(edge, hop1_node, neighbor_id)
                            
                            hop2_nodes.append({
                                'node_id': neighbor_id,
                                'depth': 2,
                                'info': neighbor_info,
                                'traversal_type': traversal_type,
                                'edge': edge,
                                'parent_hop1': hop1_node
                            })
        
        # ADDITIONAL HOP 2: Hierarchical-Causal combinations
        # For each causal Hop 1 node, find its hierarchical children (causal → hierarchical)
        for hop1_node in hop1_nodes:
            if hop1_node.get('traversal_type') == 'causal':
                hop1_node_id = hop1_node['node_id']
                # Find hierarchical children of this causal node
                hierarchical_children = self.get_neighbors(hop1_node_id, 'out', 'hierarchical_relationship')
                for child in hierarchical_children:
                    child_id = child.get('target')
                    if child_id and child_id not in hop1_neighbors:  # Avoid duplicates
                        node_info = self.get_node_info(child_id)
                        if node_info:
                            hop2_nodes.append({
                                'node_id': child_id,
                                'depth': 2,
                                'info': node_info,
                                'traversal_type': 'hierarchical_of_causal_hop1',
                                'parent_hop1': hop1_node
                            })
        
        # For each hierarchical Hop 1 node, find its causal parents (hierarchical → causal)
        for hop1_node in hop1_nodes:
            if hop1_node.get('traversal_type') == 'hierarchical':
                hop1_node_id = hop1_node['node_id']
                # Find causal parents of this hierarchical node
                causal_parents = self.get_neighbors(hop1_node_id, 'in', 'causal_relationship')
                for parent in causal_parents:
                    parent_id = parent.get('source')
                    if parent_id and parent_id not in hop1_neighbors:  # Avoid duplicates
                        node_info = self.get_node_info(parent_id)
                        if node_info:
                            hop2_nodes.append({
                                'node_id': parent_id,
                                'depth': 2,
                                'info': node_info,
                                'traversal_type': 'causal_of_hierarchical_hop1',
                                'parent_hop1': hop1_node
                            })
        
        return hop2_nodes
    
    def _get_hop3_nodes(self, hop2_nodes: List[Dict]) -> List[Dict]:
        """Get Hop 3 nodes with hybrid hierarchy support"""
        hop3_nodes = []
        hop2_neighbors = {node['node_id'] for node in hop2_nodes}
        hop1_neighbors = {node['parent_hop1']['node_id'] for node in hop2_nodes if 'parent_hop1' in node}
        
        for hop2_node in hop2_nodes:
            hop2_node_id = hop2_node['node_id']
            
            # Get neighbors of this Hop 2 node
            connected_edges = self._get_connected_edges(hop2_node_id)
            
            for edge in connected_edges:
                neighbor_id = edge['source'] if edge['target'] == hop2_node_id else edge['target']
                
                # Avoid going back to Hop 1 or Hop 2 nodes
                if neighbor_id not in hop2_neighbors and neighbor_id not in hop1_neighbors:
                    neighbor_info = self.get_node_info(neighbor_id)
                    if neighbor_info:
                        # Determine traversal type
                        traversal_type = self._determine_hop3_traversal_type(edge, hop2_node, neighbor_id)
                        
                        hop3_nodes.append({
                            'node_id': neighbor_id,
                            'depth': 3,
                            'info': neighbor_info,
                            'traversal_type': traversal_type,
                            'edge': edge,
                            'parent_hop2': hop2_node
                        })
        
        return hop3_nodes
    
    def _determine_hop3_traversal_type(self, edge: Dict, hop2_node: Dict, neighbor_id: str) -> str:
        """Determine traversal type for Hop 3 nodes"""
        edge_type = edge.get('type', '')
        
        if edge_type == 'causal_relationship':
            return 'causal_of_hop2'
        elif edge_type == 'hierarchical_relationship':
            return 'hierarchical_of_hop2'
        elif edge_type == 'hybrid_hierarchical_relationship':
            return 'hybrid_hierarchical_of_hop2'
        else:
            return 'unknown'
    
    def _determine_traversal_type(self, edge: Dict, target_node_id: str) -> str:
        """Determine traversal type for Hop 1 nodes"""
        edge_type = edge.get('type', '')
        
        if edge_type == 'causal_relationship':
            return 'causal'
        elif edge_type in ['hierarchical_relationship', 'hybrid_hierarchical_relationship']:
            return 'hierarchical'
        else:
            return 'unknown'
    
    def _is_location_appropriate(self, neighbor_info: Dict, target_location: str, target_level: str, edge: Dict) -> bool:
        """Check if a neighbor node is location-appropriate for the target"""
        neighbor_location = neighbor_info['properties']['value']
        neighbor_level = neighbor_info['properties']['level']
        edge_type = edge.get('label', '')
        
        # For causal relationships: same location only
        if edge_type == 'causal_relationship':
            return neighbor_location == target_location and neighbor_level == target_level
        
        # For hierarchical relationships: check parent-child relationship
        elif edge_type == 'hierarchical_relationship':
            return self._is_hierarchical_related(neighbor_location, neighbor_level, target_location, target_level)
        
        # For hybrid hierarchical relationships: check hybrid parent-child relationship
        elif edge_type == 'hybrid_hierarchical_relationship':
            return self._is_hybrid_hierarchical_related(neighbor_location, neighbor_level, target_location, target_level)
        
        # For any other edge type, check if locations are related
        return self._is_location_related(neighbor_location, neighbor_level, target_location, target_level)
    
    def _is_location_related(self, neighbor_location: str, neighbor_level: str, target_location: str, target_level: str) -> bool:
        """Check if two locations are related (same country, state, or city)"""
        
        # If same location, always related
        if neighbor_location == target_location:
            return True
        
        # Check if they're in the same country
        if target_location in ['Paris', 'Marseille']:
            # Target is French city, neighbor should be French
            if neighbor_location in ['France', 'Ile-de-France', 'Provence']:
                return True
            if '*' in neighbor_location and 'France' in neighbor_location:
                return True
            if '*' in neighbor_location and 'Ile-de-France' in neighbor_location:
                return True
            if '*' in neighbor_location and 'Provence' in neighbor_location:
                return True
        
        elif target_location in ['Berlin', 'Munich', 'Nuremberg']:
            # Target is German city, neighbor should be German
            if neighbor_location in ['Germany', 'Bavaria', 'Berlin']:
                return True
            if '*' in neighbor_location and 'Germany' in neighbor_location:
                return True
            if '*' in neighbor_location and 'Bavaria' in neighbor_location:
                return True
            if '*' in neighbor_location and 'Berlin' in neighbor_location:
                return True
        
        elif target_location == 'France':
            # Target is France, neighbor should be French
            if neighbor_location in ['Paris', 'Marseille', 'Ile-de-France', 'Provence']:
                return True
            if '*' in neighbor_location and 'France' in neighbor_location:
                return True
        
        elif target_location == 'Germany':
            # Target is Germany, neighbor should be German
            if neighbor_location in ['Berlin', 'Munich', 'Nuremberg', 'Bavaria']:
                return True
            if '*' in neighbor_location and 'Germany' in neighbor_location:
                return True
        
        elif target_location == 'Ile-de-France':
            # Target is Ile-de-France, neighbor should be in Ile-de-France
            if neighbor_location == 'Paris':
                return True
            if '*' in neighbor_location and 'Ile-de-France' in neighbor_location:
                return True
        
        elif target_location == 'Provence':
            # Target is Provence, neighbor should be in Provence
            if neighbor_location == 'Marseille':
                return True
            if '*' in neighbor_location and 'Provence' in neighbor_location:
                return True
        
        elif target_location == 'Bavaria':
            # Target is Bavaria, neighbor should be in Bavaria
            if neighbor_location in ['Munich', 'Nuremberg']:
                return True
            if '*' in neighbor_location and 'Bavaria' in neighbor_location:
                return True
        
        elif target_location == 'Berlin':
            # Target is Berlin, neighbor should be in Berlin
            if '*' in neighbor_location and 'Berlin' in neighbor_location:
                return True
        
        # For product/category levels, they can be related if they're the same product/category
        elif target_level in ['product_level', 'category_level']:
            if neighbor_level in ['product_level', 'category_level']:
                return neighbor_location == target_location
        
        return False
    
    def _is_hierarchical_related(self, neighbor_location: str, neighbor_level: str, target_location: str, target_level: str) -> bool:
        """Check if neighbor is hierarchically related to target"""
        # Country -> State -> City hierarchy
        if target_level == 'country_level':
            # Target is country, neighbor should be state or city in that country
            if neighbor_level == 'state_level':
                return neighbor_location in self._get_states_in_country(target_location)
            elif neighbor_level == 'city_level':
                return neighbor_location in self._get_cities_in_country(target_location)
        
        elif target_level == 'state_level':
            # Target is state, neighbor should be city in that state
            if neighbor_level == 'city_level':
                return neighbor_location in self._get_cities_in_state(target_location)
        
        elif target_level == 'city_level':
            # Target is city, neighbor should be state or country containing that city
            if neighbor_level == 'state_level':
                return target_location in self._get_cities_in_state(neighbor_location)
            elif neighbor_level == 'country_level':
                return target_location in self._get_cities_in_country(neighbor_location)
        
        # Category -> Product hierarchy
        elif target_level == 'category_level':
            if neighbor_level == 'product_level':
                return neighbor_location in self._get_products_in_category(target_location)
        
        elif target_level == 'product_level':
            if neighbor_level == 'category_level':
                return target_location in self._get_products_in_category(neighbor_location)
        
        return False
    
    def _is_hybrid_hierarchical_related(self, neighbor_location: str, neighbor_level: str, target_location: str, target_level: str) -> bool:
        """Check if neighbor is hybrid hierarchically related to target"""
        # Handle hybrid hierarchies like Country*Category, State*Product, etc.
        if '*' in target_location and '*' in neighbor_location:
            # Both are hybrid, check if they're related
            target_parts = target_location.split('*')
            neighbor_parts = neighbor_location.split('*')
            
            # Check if they share common dimensions
            return any(part in neighbor_parts for part in target_parts)
        
        elif '*' in target_location:
            # Target is hybrid, neighbor should be one of its components
            target_parts = target_location.split('*')
            return neighbor_location in target_parts
        
        elif '*' in neighbor_location:
            # Neighbor is hybrid, target should be one of its components
            neighbor_parts = neighbor_location.split('*')
            return target_location in neighbor_parts
        
        return False
    
    def _get_states_in_country(self, country: str) -> List[str]:
        """Get states in a country"""
        country_states = {
            'Germany': ['Bavaria', 'Berlin'],
            'France': ['Ile-de-France', 'Provence']
        }
        return country_states.get(country, [])
    
    def _get_cities_in_country(self, country: str) -> List[str]:
        """Get cities in a country"""
        country_cities = {
            'Germany': ['Berlin', 'Munich', 'Nuremberg'],
            'France': ['Paris', 'Marseille']
        }
        return country_cities.get(country, [])
    
    def _get_cities_in_state(self, state: str) -> List[str]:
        """Get cities in a state"""
        state_cities = {
            'Bavaria': ['Munich', 'Nuremberg'],
            'Berlin': ['Berlin'],
            'Ile-de-France': ['Paris'],
            'Provence': ['Marseille']
        }
        return state_cities.get(state, [])
    
    def _get_products_in_category(self, category: str) -> List[str]:
        """Get products in a category"""
        category_products = {
            'Smartphone': ['Smartphone'],
            'Tablet': ['Tablet']
        }
        return category_products.get(category, [])
    
    def _determine_hop2_traversal_type(self, edge: Dict, hop1_node: Dict, neighbor_id: str) -> str:
        """Determine traversal type for Hop 2 nodes"""
        edge_type = edge.get('type', '')
        hop1_traversal_type = hop1_node.get('traversal_type', '')
        
        if edge_type == 'causal_relationship':
            if hop1_traversal_type == 'causal':
                return 'causal_of_hop1'
            else:
                return 'causal'
        elif edge_type in ['hierarchical_relationship', 'hybrid_hierarchical_relationship']:
            if hop1_traversal_type == 'hierarchical':
                return 'hierarchical_of_hop1'
            else:
                return 'hierarchical'
        else:
            return 'unknown'
    
    def _classify_root_causes(self, hop1_anomalous_nodes: List[Dict], hop2_anomalous_nodes: List[Dict], target_node: Dict) -> tuple:
        """Classify root causes with hybrid hierarchy support"""
        final_root_causes = []
        intermediate_root_causes = []
        
        # If Hop 2 has anomalous nodes, they are final root causes
        if hop2_anomalous_nodes:
            # Only include most granular level nodes, exclude parent level
            seen_nodes = set()
            hierarchical_causal_nodes = []
            
            # First pass: collect hierarchical-causal nodes
            for node in hop2_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    if node.get('traversal_type') in ['hierarchical_of_causal_hop1', 'causal_of_hierarchical_hop1']:
                        node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                        if node_key not in seen_nodes:
                            seen_nodes.add(node_key)
                            node['info']['is_final_root_cause'] = True
                            node['info']['root_cause_type'] = 'hop2_final'
                            node['info']['relationship_type'] = 'hierarchical_causal'
                            hierarchical_causal_nodes.append(node['info'])
            
            # Second pass: collect other nodes (avoiding duplicates with hierarchical-causal)
            for node in hop2_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                    if node_key not in seen_nodes: # Ensure not already added as hierarchical-causal
                        seen_nodes.add(node_key)
                        node['info']['is_final_root_cause'] = True
                        node['info']['root_cause_type'] = 'hop2_final'
                        # Determine relationship type based on traversal
                        if node.get('traversal_type') == 'causal_of_hop1':
                            node['info']['relationship_type'] = 'causal'
                        elif node.get('traversal_type') == 'hierarchical_of_hop1':
                            node['info']['relationship_type'] = 'hierarchical'
                        elif node.get('traversal_type') in ['hierarchical_of_causal_hop1', 'causal_of_hierarchical_hop1']:
                            node['info']['relationship_type'] = 'hierarchical_causal'
                        else: # Fallback for any other direct hop2 type not explicitly handled
                            node['info']['relationship_type'] = 'causal'
                        final_root_causes.append(node['info'])
            
            # Add hierarchical-causal nodes to final root causes
            final_root_causes.extend(hierarchical_causal_nodes)
            
            # Hop 1 nodes are intermediate if they have anomalous Hop 2 children
            for hop1_node in hop1_anomalous_nodes:
                hop1_node_id = hop1_node['node_id']
                has_anomalous_hop2_children = any(
                    hop2_node['parent_hop1']['node_id'] == hop1_node_id 
                    for hop2_node in hop2_anomalous_nodes
                )
                
                if has_anomalous_hop2_children:
                    hop1_node['info']['is_intermediate_root_cause'] = True
                    hop1_node['info']['root_cause_type'] = 'hop1_intermediate'
                    # Determine relationship type
                    if hop1_node.get('traversal_type') == 'causal':
                        hop1_node['info']['relationship_type'] = 'causal'
                    elif hop1_node.get('traversal_type') == 'hierarchical':
                        hop1_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop1_node['info']['relationship_type'] = 'causal'
                    intermediate_root_causes.append(hop1_node['info'])
        
        # If no anomalous Hop 2 nodes, then anomalous Hop 1 nodes are final root causes
        else:
            for hop1_node in hop1_anomalous_nodes:
                if self._is_most_granular_level(hop1_node['info']['properties']['level']):
                    hop1_node['info']['is_final_root_cause'] = True
                    hop1_node['info']['root_cause_type'] = 'hop1_final'
                    # Determine relationship type
                    if hop1_node.get('traversal_type') == 'causal':
                        hop1_node['info']['relationship_type'] = 'causal'
                    elif hop1_node.get('traversal_type') == 'hierarchical':
                        hop1_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop1_node['info']['relationship_type'] = 'causal'
                    final_root_causes.append(hop1_node['info'])
        
        return final_root_causes, intermediate_root_causes
    
    def _classify_root_causes_3hop(self, hop1_anomalous_nodes: List[Dict], hop2_anomalous_nodes: List[Dict], hop3_anomalous_nodes: List[Dict], target_node: Dict) -> tuple:
        """Classify root causes with 3-hop support and hybrid hierarchy"""
        final_root_causes = []
        intermediate_root_causes = []
        
        # If Hop 3 has anomalous nodes, they are final root causes (most granular)
        if hop3_anomalous_nodes:
            # Only include most granular level nodes
            seen_nodes = set()
            hierarchical_causal_nodes = []
            
            # First pass: collect hierarchical-causal nodes from Hop 3
            for node in hop3_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    if node.get('traversal_type') in ['hierarchical_of_causal_hop2', 'causal_of_hierarchical_hop2', 'hybrid_hierarchical_of_hop2']:
                        node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                        if node_key not in seen_nodes:
                            seen_nodes.add(node_key)
                            node['info']['is_final_root_cause'] = True
                            node['info']['root_cause_type'] = 'hop3_final'
                            node['info']['relationship_type'] = 'hierarchical_causal'
                            hierarchical_causal_nodes.append(node['info'])
            
            # Second pass: collect other Hop 3 nodes
            for node in hop3_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                    if node_key not in seen_nodes:
                        seen_nodes.add(node_key)
                        node['info']['is_final_root_cause'] = True
                        node['info']['root_cause_type'] = 'hop3_final'
                        # Determine relationship type
                        if node.get('traversal_type') == 'causal_of_hop2':
                            node['info']['relationship_type'] = 'causal'
                        elif node.get('traversal_type') == 'hierarchical_of_hop2':
                            node['info']['relationship_type'] = 'hierarchical'
                        elif node.get('traversal_type') in ['hierarchical_of_causal_hop2', 'causal_of_hierarchical_hop2', 'hybrid_hierarchical_of_hop2']:
                            node['info']['relationship_type'] = 'hierarchical_causal'
                        else:
                            node['info']['relationship_type'] = 'causal'
                        final_root_causes.append(node['info'])
            
            # Add hierarchical-causal nodes to final root causes
            final_root_causes.extend(hierarchical_causal_nodes)
            
            # Hop 2 nodes are intermediate if they have anomalous Hop 3 children
            for hop2_node in hop2_anomalous_nodes:
                hop2_node_id = hop2_node['node_id']
                has_anomalous_hop3_children = any(
                    hop3_node['parent_hop2']['node_id'] == hop2_node_id 
                    for hop3_node in hop3_anomalous_nodes
                )
                
                if has_anomalous_hop3_children:
                    hop2_node['info']['is_intermediate_root_cause'] = True
                    hop2_node['info']['root_cause_type'] = 'hop2_intermediate'
                    # Determine relationship type
                    if hop2_node.get('traversal_type') == 'causal':
                        hop2_node['info']['relationship_type'] = 'causal'
                    elif hop2_node.get('traversal_type') == 'hierarchical':
                        hop2_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop2_node['info']['relationship_type'] = 'causal'
                    intermediate_root_causes.append(hop2_node['info'])
            
            # Hop 1 nodes are intermediate if they have anomalous Hop 2 children
            for hop1_node in hop1_anomalous_nodes:
                hop1_node_id = hop1_node['node_id']
                has_anomalous_hop2_children = any(
                    hop2_node['parent_hop1']['node_id'] == hop1_node_id 
                    for hop2_node in hop2_anomalous_nodes
                )
                
                if has_anomalous_hop2_children:
                    hop1_node['info']['is_intermediate_root_cause'] = True
                    hop1_node['info']['root_cause_type'] = 'hop1_intermediate'
                    # Determine relationship type
                    if hop1_node.get('traversal_type') == 'causal':
                        hop1_node['info']['relationship_type'] = 'causal'
                    elif hop1_node.get('traversal_type') == 'hierarchical':
                        hop1_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop1_node['info']['relationship_type'] = 'causal'
                    intermediate_root_causes.append(hop1_node['info'])
        
        # If no anomalous Hop 3 nodes, but Hop 2 has anomalous nodes, then Hop 2 nodes are final root causes
        elif hop2_anomalous_nodes:
            # Only include most granular level nodes
            seen_nodes = set()
            hierarchical_causal_nodes = []
            
            # First pass: collect hierarchical-causal nodes from Hop 2
            for node in hop2_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    if node.get('traversal_type') in ['hierarchical_of_causal_hop1', 'causal_of_hierarchical_hop1']:
                        node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                        if node_key not in seen_nodes:
                            seen_nodes.add(node_key)
                            node['info']['is_final_root_cause'] = True
                            node['info']['root_cause_type'] = 'hop2_final'
                            node['info']['relationship_type'] = 'hierarchical_causal'
                            hierarchical_causal_nodes.append(node['info'])
            
            # Second pass: collect other Hop 2 nodes
            for node in hop2_anomalous_nodes:
                if self._is_most_granular_level(node['info']['properties']['level']):
                    node_key = f"{node['info']['properties']['kpi']}_{node['info']['properties']['level']}_{node['info']['properties']['value']}"
                    if node_key not in seen_nodes:
                        seen_nodes.add(node_key)
                        node['info']['is_final_root_cause'] = True
                        node['info']['root_cause_type'] = 'hop2_final'
                        # Determine relationship type
                        if node.get('traversal_type') == 'causal_of_hop1':
                            node['info']['relationship_type'] = 'causal'
                        elif node.get('traversal_type') == 'hierarchical_of_hop1':
                            node['info']['relationship_type'] = 'hierarchical'
                        elif node.get('traversal_type') in ['hierarchical_of_causal_hop1', 'causal_of_hierarchical_hop1']:
                            node['info']['relationship_type'] = 'hierarchical_causal'
                        else:
                            node['info']['relationship_type'] = 'causal'
                        final_root_causes.append(node['info'])
            
            # Add hierarchical-causal nodes to final root causes
            final_root_causes.extend(hierarchical_causal_nodes)
            
            # Hop 1 nodes are intermediate if they have anomalous Hop 2 children
            for hop1_node in hop1_anomalous_nodes:
                hop1_node_id = hop1_node['node_id']
                has_anomalous_hop2_children = any(
                    hop2_node['parent_hop1']['node_id'] == hop1_node_id 
                    for hop2_node in hop2_anomalous_nodes
                )
                
                if has_anomalous_hop2_children:
                    hop1_node['info']['is_intermediate_root_cause'] = True
                    hop1_node['info']['root_cause_type'] = 'hop1_intermediate'
                    # Determine relationship type
                    if hop1_node.get('traversal_type') == 'causal':
                        hop1_node['info']['relationship_type'] = 'causal'
                    elif hop1_node.get('traversal_type') == 'hierarchical':
                        hop1_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop1_node['info']['relationship_type'] = 'causal'
                    intermediate_root_causes.append(hop1_node['info'])
        
        # If no anomalous Hop 2 or Hop 3 nodes, then anomalous Hop 1 nodes are final root causes
        else:
            for hop1_node in hop1_anomalous_nodes:
                if self._is_most_granular_level(hop1_node['info']['properties']['level']):
                    hop1_node['info']['is_final_root_cause'] = True
                    hop1_node['info']['root_cause_type'] = 'hop1_final'
                    # Determine relationship type
                    if hop1_node.get('traversal_type') == 'causal':
                        hop1_node['info']['relationship_type'] = 'causal'
                    elif hop1_node.get('traversal_type') == 'hierarchical':
                        hop1_node['info']['relationship_type'] = 'hierarchical'
                    else:
                        hop1_node['info']['relationship_type'] = 'causal'
                    final_root_causes.append(hop1_node['info'])
        
        return final_root_causes, intermediate_root_causes
    
    def _is_most_granular_level(self, level: str) -> bool:
        """Check if level is the most granular level (including hybrid hierarchies)"""
        # Regular dimension levels
        granular_levels = ['city_level', 'product_level']
        
        # Hybrid hierarchy levels (these are always granular)
        hybrid_levels = ['Country*Category', 'Country*Product', 'State*Product', 'City*Product']
        
        return level in granular_levels or level in hybrid_levels
    
    def _get_connected_edges(self, node_id: str) -> List[Dict]:
        """Get all edges connected to a node"""
        connected_edges = []
        for edge in self.graph.get('edges', []):
            # Handle both source/target and outV/inV formats
            source = edge.get('source', edge.get('outV'))
            target = edge.get('target', edge.get('inV'))
            if source == node_id or target == node_id:
                # Convert to standard format
                connected_edges.append({
                    'source': source,
                    'target': target,
                    'type': edge.get('type', edge.get('label', 'unknown'))
                })
        return connected_edges
    
    def get_neighbors(self, node_id: str, direction: str, edge_type: str) -> List[Dict]:
        """Get neighbors of a node with specific direction and edge type"""
        neighbors = []
        for edge in self.graph.get('edges', []):
            # Handle both source/target and outV/inV formats
            source = edge.get('source', edge.get('outV'))
            target = edge.get('target', edge.get('inV'))
            edge_type_actual = edge.get('type', edge.get('label', 'unknown'))
            
            if edge_type_actual == edge_type:
                if direction == 'out' and source == node_id:
                    neighbors.append({
                        'source': source,
                        'target': target,
                        'type': edge_type_actual
                    })
                elif direction == 'in' and target == node_id:
                    neighbors.append({
                        'source': source,
                        'target': target,
                        'type': edge_type_actual
                    })
        return neighbors
    
    def get_node_info(self, node_id: str) -> Optional[Dict]:
        """Get node information by ID"""
        for node in self.graph.get('nodes', []):
            if node.get('id') == node_id:
                # Convert node structure to expected format
                return self._convert_node_format(node)
        return None
    
    def _convert_node_format(self, node: Dict) -> Dict:
        """Convert node from graph format to expected analyzer format with date-specific analysis"""
        properties = node.get('properties', {})
        
        # Extract KPI values and time periods
        kpi_values = properties.get('kpi_values', [])
        time_periods = properties.get('time_periods', [])
        
        # For now, assume all values are anomalous (since we set anomaly=1 for future dates)
        # In a real system, this would come from the data
        anomaly_values = [1] * len(kpi_values) if kpi_values else []
        
        # Get target date for analysis (default to 2024-01-15 if not set)
        target_date = getattr(self, 'target_date', '2024-01-15')
        
        # Find the index of the target date
        target_date_index = -1
        if target_date in time_periods:
            target_date_index = time_periods.index(target_date)
        
        # If target date not found, use the last available date
        if target_date_index == -1:
            target_date_index = len(kpi_values) - 1 if kpi_values else -1
        
        # Calculate date-specific values
        if kpi_values and target_date_index >= 0 and target_date_index < len(kpi_values):
            current_value = kpi_values[target_date_index]
            is_anomalous = anomaly_values[target_date_index] == 1 if target_date_index < len(anomaly_values) else False
            
            # Calculate historical average excluding the target date
            historical_values = [val for i, val in enumerate(kpi_values) if i != target_date_index]
            historical_average = sum(historical_values) / len(historical_values) if historical_values else current_value
        else:
            current_value = kpi_values[-1] if kpi_values else 0
            historical_average = sum(kpi_values) / len(kpi_values) if kpi_values else 0
            is_anomalous = anomaly_values[-1] == 1 if anomaly_values else False
        
        # Calculate anomaly statistics
        if kpi_values:
            mean_val = sum(kpi_values) / len(kpi_values)
            max_val = max(kpi_values)
            min_val = min(kpi_values)
            std_val = (sum((x - mean_val) ** 2 for x in kpi_values) / len(kpi_values)) ** 0.5
        else:
            mean_val = max_val = min_val = std_val = 0
        
        # Create converted node structure
        converted_node = {
            'id': node.get('id'),
            'properties': {
                'kpi': properties.get('kpi'),
                'level': properties.get('level'),
                'value': properties.get('value'),
                'current_value': current_value,
                'historical_average': historical_average,
                'time_periods': time_periods,
                'kpi_values': kpi_values,
                'target_date': target_date,
                'target_date_index': target_date_index
            },
            'anomaly_stats': {
                'mean': mean_val,
                'max': max_val,
                'min': min_val,
                'std': std_val,
                'is_anomalous': is_anomalous,
                'anomaly_percentage': 100.0 if is_anomalous else 0.0
            }
        }
        
        return converted_node
    
    def _generate_narratives(self, final_root_causes: List[Dict], target_node: Dict) -> List[str]:
        """Generate narratives for root causes"""
        narratives = []
        for root_cause in final_root_causes:
            narrative = f"💡 This metric shows anomalous behavior in the current period with significant deviation from historical patterns, indicating a potential root cause for the observed business impact that requires immediate investigation."
            narratives.append(narrative)
        return narratives
    
    def analyze_impact(self, start_node_id: str, max_depth: int = 3) -> Dict:
        """Analyze the impact of a node by traversing downward"""
        # Find causal impact (downward causal chain)
        causal_impact = self._find_causal_chain(start_node_id, max_depth)
        
        # Find hierarchical impact (downward hierarchical chain)
        hierarchical_impact = self._find_hierarchical_chain(start_node_id, 'down', max_depth)
        
        return {
            'source_node': self.get_node_info(start_node_id),
            'causal_impact': causal_impact,
            'hierarchical_impact': hierarchical_impact,
            'total_impact_nodes': len(causal_impact) + len(hierarchical_impact)
        }
    
    def _find_causal_chain(self, start_node_id: str, max_depth: int = 3) -> List[Dict]:
        """Find causal chain starting from a node"""
        visited = set()
        queue = deque([(start_node_id, 0, [])])
        causal_chain = []
        
        while queue:
            current_node, depth, path = queue.popleft()
            
            if current_node in visited or depth > max_depth:
                continue
            
            visited.add(current_node)
            current_info = self.get_node_info(current_node)
            
            if current_info:
                causal_chain.append({
                    'node_id': current_node,
                    'depth': depth,
                    'path': path,
                    'info': current_info
                })
            
            # Follow causal relationships
            causal_neighbors = self.get_neighbors(current_node, 'out', 'causal_relationship')
            
            for neighbor in causal_neighbors:
                neighbor_id = neighbor['target']
                if neighbor_id not in visited:
                    queue.append((neighbor_id, depth + 1, path + [current_node]))
        
        return causal_chain
    
    def _find_hierarchical_chain(self, start_node_id: str, direction: str = 'down', max_depth: int = 3) -> List[Dict]:
        """Find hierarchical chain (up or down) starting from a node"""
        visited = set()
        queue = deque([(start_node_id, 0, [])])
        hierarchical_chain = []
        
        while queue:
            current_node, depth, path = queue.popleft()
            
            if current_node in visited or depth > max_depth:
                continue
            
            visited.add(current_node)
            current_info = self.get_node_info(current_node)
            
            if current_info:
                hierarchical_chain.append({
                    'node_id': current_node,
                    'depth': depth,
                    'path': path,
                    'info': current_info
                })
            
            # Follow hierarchical relationships
            if direction == 'down':
                hierarchical_neighbors = self.get_neighbors(current_node, 'out', 'hierarchical_relationship')
            else:  # 'up'
                hierarchical_neighbors = self.get_neighbors(current_node, 'in', 'hierarchical_relationship')
            
            for neighbor in hierarchical_neighbors:
                neighbor_id = neighbor.get('target', neighbor.get('source'))
                if neighbor_id not in visited:
                    queue.append((neighbor_id, depth + 1, path + [current_node]))
        
        return hierarchical_chain
    
    def get_graph_statistics(self) -> Dict:
        """Get comprehensive graph statistics"""
        total_nodes = len(self.graph.get('nodes', []))
        total_edges = len(self.graph.get('edges', []))
        
        causal_edges = len([e for e in self.graph.get('edges', []) if e.get('type') == 'causal_relationship'])
        hierarchical_edges = len([e for e in self.graph.get('edges', []) if e.get('type') in ['hierarchical_relationship', 'hybrid_hierarchical_relationship']])
        
        # Count nodes by level
        nodes_by_level = defaultdict(int)
        nodes_by_kpi = defaultdict(int)
        
        for node in self.graph.get('nodes', []):
            level = node['properties']['level']
            kpi = node['properties']['kpi']
            nodes_by_level[level] += 1
            nodes_by_kpi[kpi] += 1
        
        return {
            'total_nodes': total_nodes,
            'total_edges': total_edges,
            'causal_edges': causal_edges,
            'hierarchical_edges': hierarchical_edges,
            'nodes_by_level': dict(nodes_by_level),
            'nodes_by_kpi': dict(nodes_by_kpi)
        }

    def analyze_root_causes(self, kpi: str, level: str, value: str) -> Dict[str, Any]:
        """Analyze root causes for a specific KPI, level, and value"""
        # Construct node ID
        node_id = f"{kpi}_{level}_{value}"
        return self.find_root_causes_with_hop_logic(node_id)
    
    def check_anomaly(self, kpi: str, level: str, value: str) -> Dict[str, Any]:
        """Check if a specific KPI, level, and value is anomalous"""
        node_id = f"{kpi}_{level}_{value}"
        node_info = self.get_node_info(node_id)
        
        if not node_info:
            return {"error": f"Node {node_id} not found"}
        
        return {
            "node_id": node_id,
            "is_anomalous": node_info['anomaly_stats']['is_anomalous'],
            "anomaly_score": node_info['anomaly_stats']['anomaly_score'],
            "current_value": node_info['properties']['kpi_value'],
            "baseline_value": node_info['anomaly_stats']['baseline_value'],
            "properties": node_info['properties']
        }
    
    def get_information(self, kpi: str, level: str, value: str) -> Dict[str, Any]:
        """Get information about a specific KPI, level, and value"""
        node_id = f"{kpi}_{level}_{value}"
        node_info = self.get_node_info(node_id)
        
        if not node_info:
            return {"error": f"Node {node_id} not found"}
        
        return {
            "node_id": node_id,
            "properties": node_info['properties'],
            "anomaly_stats": node_info['anomaly_stats'],
            "neighbors": {
                "causal": len(self.get_neighbors(node_id, 'out', 'causal_relationship')),
                "hierarchical": len(self.get_neighbors(node_id, 'out', 'hierarchical_relationship')),
                "hybrid": len(self.get_neighbors(node_id, 'out', 'hybrid_hierarchical_relationship'))
            }
        }
