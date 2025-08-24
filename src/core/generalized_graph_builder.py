#!/usr/bin/env python3
"""
Generalized Graph Builder
Builds graphs dynamically based on user-defined metadata and real data
"""

import json
import os
from typing import Dict, List, Any
from .metadata_manager import MetadataManager, SystemMetadata
from .simple_data_loader import SimpleDataLoader

class GeneralizedGraphBuilder:
    """Builds a generalized graph from metadata and data"""
    
    def __init__(self, metadata_manager: MetadataManager = None, data_loader: SimpleDataLoader = None):
        self.metadata_manager = metadata_manager or MetadataManager()
        self.data_loader = data_loader or SimpleDataLoader()
        self.graph = {"nodes": [], "edges": []}
    
    def build_generalized_graph(self) -> Dict[str, Any]:
        """Build the complete graph with hybrid hierarchies"""
        print("🏗️ Building generalized graph with hybrid hierarchies...")
        
        # Load data first
        self.data_loader.load_all_data()
        
        # Load metadata
        metadata = self.metadata_manager.metadata
        
        # Build nodes for all dimension sets
        self._build_dimension_set_nodes(metadata.dimension_sets)
        
        # Build nodes for hybrid hierarchies
        self._build_hybrid_hierarchy_nodes(metadata.hybrid_hierarchies)
        
        # Build causal relationships
        self._build_causal_relationships(metadata.causal_relationships)
        
        # Build hierarchical relationships within dimension sets
        self._build_dimension_set_hierarchies(metadata.dimension_sets)
        
        # Build hybrid hierarchy relationships
        self._build_hybrid_hierarchy_relationships(metadata.hybrid_hierarchies)
        
        # Save the graph
        self._save_graph()
        
        print(f"✅ Graph built successfully with {len(self.graph['nodes'])} nodes and {len(self.graph['edges'])} edges")
        return self.graph
    
    def _build_dimension_set_nodes(self, dimension_sets: List):
        """Build nodes for regular dimension sets"""
        print("📊 Building dimension set nodes...")
        
        for dimension_set in dimension_sets:
            print(f"  Processing dimension set: {dimension_set.name}")
            for level in dimension_set.dimensions:
                print(f"    Processing level: {level}")
                values = dimension_set.values.get(level, [])
                print(f"      Values: {values}")
                for value in values:
                    print(f"        Processing value: {value}")
                    # Get KPI data for this dimension
                    for kpi in self.metadata_manager.metadata.kpis:
                        print(f"          Processing KPI: {kpi.name}")
                        node_data = self._create_node_data(kpi.name, level, value)
                        if node_data:
                            self.graph["nodes"].append(node_data)
                            print(f"            ✅ Created node: {node_data['id']}")
                        else:
                            print(f"            ❌ Failed to create node for {kpi.name}_{level}_{value}")
    
    def _build_hybrid_hierarchy_nodes(self, hybrid_hierarchies: List):
        """Build nodes for hybrid hierarchies"""
        print("🔗 Building hybrid hierarchy nodes...")
        
        for hybrid in hybrid_hierarchies:
            print(f"  Processing hybrid hierarchy: {hybrid.name}")
            print(f"    Values: {hybrid.values}")
            for value in hybrid.values:
                print(f"      Processing value: {value}")
                # Get KPI data for this hybrid dimension
                for kpi in self.metadata_manager.metadata.kpis:
                    print(f"        Processing KPI: {kpi.name}")
                    node_data = self._create_node_data(kpi.name, hybrid.name, value)
                    if node_data:
                        self.graph["nodes"].append(node_data)
                        print(f"          ✅ Created node: {node_data['id']}")
                    else:
                        print(f"          ❌ Failed to create node for {kpi.name}_{hybrid.name}_{value}")
    
    def _create_node_data(self, kpi: str, level: str, value: str) -> Dict[str, Any]:
        """Create node data with KPI information"""
        # Get KPI data from loader
        data = self.data_loader.get_kpi_data(kpi, level, value)
        if not data:
            print(f"            No data found for {kpi} at {level} for {value}")
            return None
        
        # Calculate anomaly statistics
        stats = self.data_loader.calculate_anomaly_stats(
            data['kpi_values'], 
            data['anomaly_values']
        )
        
        # Get current information
        current_date = self.data_loader.get_current_date(level, value)
        current_value = data['kpi_values'][-1] if data['kpi_values'] else 0
        historical_average = stats['mean']
        
        return {
            "id": f"{kpi}_{level}_{value}",
            "properties": {
                "kpi": kpi,
                "level": level,
                "value": value,
                "kpi_values": data['kpi_values'],
                "time_periods": data['time_periods'],
                "current_date": current_date,
                "current_value": current_value,
                "historical_average": historical_average
            },
            "anomaly_stats": stats
        }
    
    def _build_causal_relationships(self, causal_relationships: List):
        """Build causal relationship edges"""
        print("🔗 Building causal relationships...")
        
        for relationship in causal_relationships:
            # Find all nodes for cause KPI
            cause_nodes = [node for node in self.graph["nodes"] 
                          if node["properties"]["kpi"] == relationship.cause_kpi]
            
            # Find all nodes for effect KPI
            effect_nodes = [node for node in self.graph["nodes"] 
                           if node["properties"]["kpi"] == relationship.effect_kpi]
            
            # Create edges between cause-effect pairs of the SAME LOCATION
            for cause_node in cause_nodes:
                cause_location = cause_node["properties"]["value"]
                cause_level = cause_node["properties"]["level"]
                
                # Find effect nodes with the SAME location
                for effect_node in effect_nodes:
                    effect_location = effect_node["properties"]["value"]
                    effect_level = effect_node["properties"]["level"]
                    
                    # Only create causal relationship if they're in the same location
                    if self._is_same_location(cause_location, cause_level, effect_location, effect_level):
                        edge = {
                            "source": cause_node["id"],
                            "target": effect_node["id"],
                            "type": "causal_relationship",
                            "properties": {
                                "relationship_type": relationship.relationship_type,
                                "strength": relationship.strength
                            }
                        }
                        self.graph["edges"].append(edge)
    
    def _is_same_location(self, cause_location: str, cause_level: str, effect_location: str, effect_level: str) -> bool:
        """Check if two nodes are in the same location for causal relationships"""
        
        # If same location, always related
        if cause_location == effect_location:
            return True
        
        # For hybrid hierarchies, check if they share components
        if '*' in cause_location and '*' in effect_location:
            cause_parts = cause_location.split('*')
            effect_parts = effect_location.split('*')
            # Check if they share any component
            return any(part in effect_parts for part in cause_parts)
        
        # For regular hierarchies, check parent-child relationships
        if cause_level == "country_level" and effect_level in ["state_level", "city_level"]:
            # Check if effect is in the cause country
            if cause_location == "France" and effect_location in ["Paris", "Marseille", "Ile-de-France", "Provence"]:
                return True
            if cause_location == "Germany" and effect_location in ["Berlin", "Munich", "Nuremberg", "Bavaria"]:
                return True
        
        if cause_level == "state_level" and effect_level == "city_level":
            # Check if effect city is in the cause state
            if cause_location == "Ile-de-France" and effect_location == "Paris":
                return True
            if cause_location == "Provence" and effect_location == "Marseille":
                return True
            if cause_location == "Bavaria" and effect_location in ["Munich", "Nuremberg"]:
                return True
            if cause_location == "Berlin" and effect_location == "Berlin":
                return True
        
        # For product/category hierarchies
        if cause_level == "category_level" and effect_level == "product_level":
            # Check if effect product is in the cause category
            if cause_location == "Smartphone" and effect_location in ["Galaxy", "iPhone"]:
                return True
            if cause_location == "Tablet" and effect_location in ["Galaxy Tab", "iPad"]:
                return True
        
        return False
    
    def _build_dimension_set_hierarchies(self, dimension_sets: List):
        """Build hierarchical relationships within dimension sets"""
        print("📊 Building dimension set hierarchies...")
        
        for dimension_set in dimension_sets:
            dimensions = dimension_set.dimensions
            
            # Create parent-child relationships between adjacent levels
            for i in range(len(dimensions) - 1):
                parent_level = dimensions[i]
                child_level = dimensions[i + 1]
                
                # Create hierarchical edges
                self._create_hierarchical_edges(parent_level, child_level, dimension_set.values)
    
    def _build_hybrid_hierarchy_relationships(self, hybrid_hierarchies: List):
        """Build relationships for hybrid hierarchies"""
        print("🔗📊 Building hybrid hierarchy relationships...")
        
        for hybrid in hybrid_hierarchies:
            # Create relationships with parent hierarchies
            for parent in hybrid.parents:
                self._create_hybrid_parent_relationships(hybrid, parent)
    
    def _create_hierarchical_edges(self, parent_level: str, child_level: str, values: Dict):
        """Create hierarchical edges between parent and child levels"""
        parent_values = values.get(parent_level, [])
        child_values = values.get(child_level, [])
        
        # Define parent-child mappings (this would come from business logic)
        parent_child_mappings = self._get_parent_child_mappings(parent_level, child_level)
        
        for parent_value in parent_values:
            for child_value in child_values:
                # Check if this is a valid parent-child relationship
                if self._is_valid_parent_child(parent_value, child_value, parent_child_mappings):
                    # Create edges for all KPIs
                    for kpi in self.metadata_manager.metadata.kpis:
                        parent_node_id = f"{kpi.name}_{parent_level}_{parent_value}"
                        child_node_id = f"{kpi.name}_{child_level}_{child_value}"
                        
                        # Check if both nodes exist
                        if (any(node["id"] == parent_node_id for node in self.graph["nodes"]) and
                            any(node["id"] == child_node_id for node in self.graph["nodes"])):
                            
                            edge = {
                                "source": parent_node_id,
                                "target": child_node_id,
                                "type": "hierarchical_relationship",
                                "properties": {
                                    "parent_level": parent_level,
                                    "child_level": child_level,
                                    "relationship_type": "hierarchical"
                                }
                            }
                            self.graph["edges"].append(edge)
    
    def _create_hybrid_parent_relationships(self, hybrid, parent):
        """Create relationships between hybrid hierarchy and its parents"""
        # This is a complex relationship that needs business logic
        # For now, we'll create relationships based on the hybrid hierarchy structure
        
        for hybrid_value in hybrid.values:
            # Parse hybrid value to extract components
            components = hybrid_value.split('*')
            if len(components) != 2:
                continue
            
            # Create relationships based on parent type
            if parent in ["country_level", "state_level", "city_level", "category_level", "product_level"]:
                # Direct relationship to a dimension level
                self._create_hybrid_dimension_relationship(hybrid, hybrid_value, parent, components)
            elif "*" in parent:
                # Relationship to another hybrid hierarchy
                self._create_hybrid_hybrid_relationship(hybrid, hybrid_value, parent)
    
    def _create_hybrid_dimension_relationship(self, hybrid, hybrid_value, parent_level, components):
        """Create relationship between hybrid and dimension level"""
        # Determine which component corresponds to the parent level
        if parent_level == "country_level":
            parent_value = components[0]  # First component is country
        elif parent_level == "state_level":
            parent_value = components[0]  # First component is state
        elif parent_level == "city_level":
            parent_value = components[0]  # First component is city
        elif parent_level == "category_level":
            parent_value = components[1]  # Second component is category
        elif parent_level == "product_level":
            parent_value = components[1]  # Second component is product
        else:
            return
        
        # Create edges for all KPIs
        for kpi in self.metadata_manager.metadata.kpis:
            hybrid_node_id = f"{kpi.name}_{hybrid.name}_{hybrid_value}"
            parent_node_id = f"{kpi.name}_{parent_level}_{parent_value}"
            
            # Check if both nodes exist
            if (any(node["id"] == hybrid_node_id for node in self.graph["nodes"]) and
                any(node["id"] == parent_node_id for node in self.graph["nodes"])):
                
                edge = {
                    "source": parent_node_id,
                    "target": hybrid_node_id,
                    "type": "hybrid_hierarchical_relationship",
                    "properties": {
                        "parent_level": parent_level,
                        "hybrid_level": hybrid.name,
                        "relationship_type": "hybrid_hierarchical"
                    }
                }
                self.graph["edges"].append(edge)
    
    def _create_hybrid_hybrid_relationship(self, hybrid, hybrid_value, parent_hybrid_name):
        """Create relationship between two hybrid hierarchies"""
        # This would require business logic to determine the relationship
        # For now, we'll create a placeholder
        pass
    
    def _get_parent_child_mappings(self, parent_level: str, child_level: str) -> Dict[str, List[str]]:
        """Get parent-child mappings for hierarchical relationships"""
        # This would come from business logic or configuration
        # For now, using simple mappings
        mappings = {
            ("country_level", "state_level"): {
                "Germany": ["Bavaria", "Berlin"],
                "France": ["Ile-de-France", "Provence"]
            },
            ("state_level", "city_level"): {
                "Bavaria": ["Munich", "Nuremberg"],
                "Berlin": ["Berlin"],
                "Ile-de-France": ["Paris"],
                "Provence": ["Marseille"]
            }
        }
        
        return mappings.get((parent_level, child_level), {})
    
    def _is_valid_parent_child(self, parent_value: str, child_value: str, mappings: Dict) -> bool:
        """Check if parent-child relationship is valid"""
        if parent_value in mappings:
            return child_value in mappings[parent_value]
        return False
    
    def _save_graph(self):
        """Save the graph to JSON file"""
        graph_file = "data/generalized_graph.json"
        os.makedirs(os.path.dirname(graph_file), exist_ok=True)
        
        with open(graph_file, 'w') as f:
            json.dump(self.graph, f, indent=2)
        
        print(f"💾 Graph saved to {graph_file}")
    
    def validate_graph(self, graph: Dict[str, Any]) -> bool:
        """Validate the generated graph"""
        try:
            # Check basic structure
            if 'nodes' not in graph or 'edges' not in graph:
                print("❌ Graph missing nodes or edges")
                return False
            
            if not graph['nodes']:
                print("❌ No nodes in graph")
                return False
            
            # Check node structure
            for node in graph['nodes']:
                if 'id' not in node or 'properties' not in node:
                    print("❌ Invalid node structure")
                    return False
            
            # Check edge structure
            for edge in graph['edges']:
                if 'source' not in edge or 'target' not in edge or 'type' not in edge:
                    print("❌ Invalid edge structure")
                    return False
            
            print("✅ Graph validation passed")
            return True
            
        except Exception as e:
            print(f"❌ Graph validation failed: {e}")
            return False
