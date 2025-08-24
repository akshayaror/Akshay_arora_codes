#!/usr/bin/env python3
"""
Demo script showing how the system works with different use cases
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.analyzers.generalized_analyzer import GeneralizedAnalyzer
from src.core.query_processor import QueryProcessor
from src.core.metadata_manager import MetadataManager
from narrative_generator import NarrativeGenerator

def demo_use_case(metadata_file: str, query: str, description: str):
    """Demonstrate a specific use case"""
    print(f"\n{'='*60}")
    print(f"🎯 DEMO: {description}")
    print(f"📁 Metadata: {metadata_file}")
    print(f"❓ Query: {query}")
    print(f"{'='*60}")
    
    try:
        # Initialize with different metadata
        metadata_manager = MetadataManager(metadata_file)
        query_processor = QueryProcessor(metadata_manager)
        analyzer = GeneralizedAnalyzer(metadata_manager)
        narrative_generator = NarrativeGenerator()
        
        # Process query
        print(f"\n🔍 Processing query...")
        query_info = query_processor.process_query(query)
        
        print(f"✅ Query Type: {query_info.get('query_type', 'Unknown')}")
        print(f"✅ Target KPI: {query_info.get('target_kpi', 'None')}")
        print(f"✅ Target Level: {query_info.get('target_level', 'None')}")
        print(f"✅ Target Value: {query_info.get('target_value', 'None')}")
        print(f"✅ Target Date: {query_info.get('target_date', 'None')}")
        
        # Show metadata info
        metadata = metadata_manager.metadata
        print(f"\n📊 Metadata Info:")
        print(f"   • Dimension Sets: {len(metadata.get('dimension_sets', []))}")
        print(f"   • KPIs: {len(metadata.get('kpis', []))}")
        print(f"   • Causal Relationships: {len(metadata.get('causal_relationships', []))}")
        print(f"   • Time Periods: {len(metadata.get('time_periods', []))}")
        
        # Show sample KPIs
        kpis = metadata.get('kpis', [])
        if kpis:
            print(f"   • Sample KPIs: {[kpi.get('name', '') for kpi in kpis[:3]]}")
        
        # Show sample dimensions
        dimension_sets = metadata.get('dimension_sets', [])
        if dimension_sets:
            first_set = dimension_sets[0]
            dimensions = first_set.get('dimensions', [])
            print(f"   • Sample Dimensions: {dimensions[:3]}")
        
        print(f"\n✅ Use case configured successfully!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def main():
    """Demonstrate different use cases"""
    print("🚀 Generalized Anomaly Analysis System - Use Case Demonstrations")
    print("This shows how the system can work with ANY domain by changing metadata!")
    
    # Demo 1: Current E-commerce use case
    demo_use_case(
        "data/system_metadata.json",
        "What is the revenue of Germany on 2024-01-15?",
        "E-commerce (Current Configuration)"
    )
    
    # Demo 2: Retail use case
    demo_use_case(
        "data/retail_metadata.json",
        "What is the revenue of North region on 2024-Jan?",
        "Retail Store Analytics"
    )
    
    # Demo 3: Manufacturing use case
    demo_use_case(
        "data/manufacturing_metadata.json",
        "What is the production volume of Plant A on 2024-Jan?",
        "Manufacturing Operations"
    )
    
    # Demo 4: Healthcare use case
    demo_use_case(
        "data/healthcare_metadata.json",
        "What is the patient satisfaction of General Hospital on 2024-01-15?",
        "Healthcare Analytics"
    )
    
    print(f"\n{'='*60}")
    print("🎯 KEY INSIGHTS:")
    print("✅ Same system code works with ANY domain")
    print("✅ Only metadata configuration changes")
    print("✅ No code modifications needed")
    print("✅ Completely generalized and reusable")
    print("✅ Supports any KPIs, dimensions, and relationships")
    print(f"{'='*60}")
    
    print(f"\n📋 To use with your own data:")
    print("1. Create metadata JSON file with your configuration")
    print("2. Prepare CSV files with your data")
    print("3. Update metadata path in run_generalized_query.py")
    print("4. Run queries in natural language!")
    
    print(f"\n📖 See USER_INPUTS_GUIDE.md for detailed instructions")

if __name__ == "__main__":
    main()
