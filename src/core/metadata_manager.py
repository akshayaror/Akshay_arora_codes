#!/usr/bin/env python3
"""
Metadata Manager
Handles user-defined data structures and configurations for generalized graph building
"""

import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class DimensionSet:
    """Dimension set configuration"""
    name: str
    dimensions: List[str]
    values: Dict[str, List[str]]

@dataclass
class HybridHierarchy:
    """Hybrid hierarchy configuration"""
    name: str
    dimensions: List[str]
    parents: List[str]
    values: List[str]

@dataclass
class KPIDefinition:
    """KPI definition"""
    name: str
    display_name: str
    unit: str
    direction: str
    base_value: float = 0.0

@dataclass
class CausalRelationship:
    """Causal relationship between KPIs"""
    cause_kpi: str
    effect_kpi: str
    relationship_type: str
    strength: float

@dataclass
class SystemMetadata:
    """Complete system metadata configuration"""
    dimension_sets: List[DimensionSet]
    hybrid_hierarchies: List[HybridHierarchy]
    kpis: List[KPIDefinition]
    causal_relationships: List[CausalRelationship]
    time_periods: List[str]
    max_traversal_depth: int = 2

class MetadataManager:
    """Manages system metadata and configuration"""
    
    def __init__(self, metadata_file: str = None):
        """Initialize with metadata file or create default structure"""
        if metadata_file is None:
            # Default to data directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            metadata_file = os.path.join(current_dir, "..", "..", "data", "system_metadata.json")
        
        self.metadata_file = metadata_file
        self.metadata = self._load_or_create_metadata()
    
    def _load_or_create_metadata(self) -> SystemMetadata:
        """Load existing metadata or create default structure"""
        if os.path.exists(self.metadata_file):
            return self._load_metadata()
        else:
            return self._create_default_metadata()
    
    def _load_metadata(self) -> SystemMetadata:
        """Load metadata from JSON file"""
        with open(self.metadata_file, 'r') as f:
            data = json.load(f)
        
        # Convert JSON back to dataclass objects
        dimension_sets = [DimensionSet(**ds) for ds in data['dimension_sets']]
        
        # Load hybrid hierarchies if they exist
        hybrid_hierarchies = []
        if 'hybrid_hierarchies' in data:
            hybrid_hierarchies = [HybridHierarchy(**hh) for hh in data['hybrid_hierarchies']]
        
        kpis = [KPIDefinition(**kpi) for kpi in data['kpis']]
        causal_relationships = [CausalRelationship(**cr) for cr in data['causal_relationships']]
        
        return SystemMetadata(
            dimension_sets=dimension_sets,
            hybrid_hierarchies=hybrid_hierarchies,
            kpis=kpis,
            causal_relationships=causal_relationships,
            time_periods=data['time_periods'],
            max_traversal_depth=data.get('max_traversal_depth', 2)
        )
    
    def _create_default_metadata(self) -> SystemMetadata:
        """Create default metadata structure with simplified dimension sets"""
        # Default dimension sets (Set1=[Country,State,City], Set2=[Category,Product])
        # Values will be populated from real data
        dimension_sets = [
            DimensionSet(
                name="Set1",
                dimensions=["country_level", "state_level", "city_level"],
                values={
                    "country_level": [],  # Will be populated from CSV
                    "state_level": [],    # Will be populated from CSV
                    "city_level": []      # Will be populated from CSV
                }
            ),
            DimensionSet(
                name="Set2",
                dimensions=["category_level", "product_level"],
                values={
                    "category_level": [],  # Will be populated from CSV
                    "product_level": []    # Will be populated from CSV
                }
            )
        ]
        
        # Default hybrid hierarchies
        hybrid_hierarchies = [
            HybridHierarchy(
                name="Country*Category",
                dimensions=["country_level", "category_level"],
                parents=["country_level", "category_level"],
                values=[]
            ),
            HybridHierarchy(
                name="Country*Product",
                dimensions=["country_level", "product_level"],
                parents=["Country*Category"],
                values=[]
            ),
            HybridHierarchy(
                name="State*Product",
                dimensions=["state_level", "product_level"],
                parents=["country_level", "category_level", "Country*Category"],
                values=[]
            ),
            HybridHierarchy(
                name="City*Product",
                dimensions=["city_level", "product_level"],
                parents=["category_level", "state_level", "Country*State", "State*Product"],
                values=[]
            )
        ]
        
        # Default KPIs (can be overridden by user)
        kpis = [
            KPIDefinition("num_customers", "Number of Customers", "count", "higher_better", 1000.0),
            KPIDefinition("num_orders", "Number of Orders", "count", "higher_better", 800.0),
            KPIDefinition("total_revenue", "Total Revenue", "currency", "higher_better", 50000.0),
            KPIDefinition("arpu", "Average Revenue Per User", "currency", "higher_better", 62.5),
            KPIDefinition("aov", "Average Order Value", "currency", "higher_better", 62.5)
        ]
        
        # Default causal relationships (can be overridden by user)
        causal_relationships = [
            CausalRelationship("num_customers", "num_orders", "direct", 0.8),
            CausalRelationship("num_orders", "total_revenue", "direct", 0.9),
            CausalRelationship("aov", "total_revenue", "direct", 0.7),
            CausalRelationship("total_revenue", "arpu", "direct", 0.6)
        ]
        
        # Default time periods (will be populated from CSV data)
        time_periods = []
        
        metadata = SystemMetadata(
            dimension_sets=dimension_sets,
            hybrid_hierarchies=hybrid_hierarchies,
            kpis=kpis,
            causal_relationships=causal_relationships,
            time_periods=time_periods
        )
        
        # Save the default metadata
        self.save_metadata(metadata)
        return metadata
    
    def populate_from_data(self, data_loader):
        """Populate metadata with real data from CSV files"""
        print("📊 Populating metadata with real data...")
        
        # Load all data
        data_loader.load_all_data()
        
        # Populate dimension values from real data
        for ds in self.metadata.dimension_sets:
            for dimension in ds.dimensions:
                values = data_loader.get_dimension_values(dimension)
                ds.values[dimension] = values
                print(f"   • {dimension}: {len(values)} values")
        
        # Populate time periods from real data
        self.metadata.time_periods = data_loader.get_time_periods()
        print(f"   • Time periods: {len(self.metadata.time_periods)} periods")
        
        # Update KPIs based on available data
        available_kpis = data_loader.get_available_kpis()
        print(f"   • Available KPIs: {available_kpis}")
        
        # Save updated metadata
        self.save_metadata()
        print("✅ Metadata populated with real data")
    
    def save_metadata(self, metadata: SystemMetadata = None):
        """Save metadata to JSON file"""
        if metadata is None:
            metadata = self.metadata
        
        # Convert dataclass to dict
        metadata_dict = asdict(metadata)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.metadata_file), exist_ok=True)
        
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata_dict, f, indent=2)
        
        print(f"✅ Metadata saved to {self.metadata_file}")
    
    def get_dimension_hierarchy(self) -> Dict[str, List[str]]:
        """Get dimension hierarchy for graph building"""
        hierarchy = {}
        
        for ds in self.metadata.dimension_sets:
            dimensions = ds.dimensions
            # Create hierarchy within each set
            for i in range(len(dimensions) - 1):
                parent_level = dimensions[i]
                child_level = dimensions[i + 1]
                hierarchy[parent_level] = [child_level]
        
        return hierarchy
    
    def get_causal_relationships(self) -> List[Dict[str, str]]:
        """Get causal relationships for graph building"""
        return [
            {
                "cause": cr.cause_kpi,
                "effect": cr.effect_kpi,
                "type": cr.relationship_type,
                "strength": cr.strength
            }
            for cr in self.metadata.causal_relationships
        ]
    
    def get_kpi_names(self) -> List[str]:
        """Get list of KPI names"""
        return [kpi.name for kpi in self.metadata.kpis]
    
    def get_dimension_levels(self) -> List[str]:
        """Get list of all dimension levels"""
        all_levels = []
        for ds in self.metadata.dimension_sets:
            all_levels.extend(ds.dimensions)
        return all_levels
    
    def get_dimension_values(self) -> Dict[str, List[str]]:
        """Get all dimension values by level"""
        all_values = {}
        for ds in self.metadata.dimension_sets:
            all_values.update(ds.values)
        return all_values
    
    def validate_metadata(self) -> bool:
        """Validate metadata structure"""
        try:
            # Check for required fields
            if not self.metadata.dimension_sets:
                print("❌ No dimension sets defined")
                return False
            
            if not self.metadata.kpis:
                print("❌ No KPIs defined")
                return False
            
            if not self.metadata.time_periods:
                print("⚠️ No time periods defined (will be populated from data)")
            
            # Check dimension sets structure
            for ds in self.metadata.dimension_sets:
                if not ds.dimensions:
                    print(f"❌ No dimensions defined for {ds.name}")
                    return False
                
                if not ds.values:
                    print(f"⚠️ No values defined for {ds.name} (will be populated from data)")
            
            print("✅ Metadata validation passed")
            return True
            
        except Exception as e:
            print(f"❌ Metadata validation failed: {e}")
            return False
