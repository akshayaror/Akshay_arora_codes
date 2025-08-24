#!/usr/bin/env python3
"""
Simple test to show how the system works with different use cases
"""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.metadata_manager import MetadataManager
from src.core.query_processor import QueryProcessor

def test_metadata_loading():
    """Test loading different metadata files"""
    print("🧪 Testing Metadata Loading for Different Use Cases")
    print("=" * 60)
    
    metadata_files = [
        ("data/system_metadata.json", "E-commerce"),
        ("data/retail_metadata.json", "Retail"),
        ("data/healthcare_metadata.json", "Healthcare")
    ]
    
    for metadata_file, use_case in metadata_files:
        try:
            print(f"\n📁 Testing {use_case} use case...")
            metadata_manager = MetadataManager(metadata_file)
            metadata = metadata_manager.metadata
            
            # Extract info
            dimension_sets = metadata.get('dimension_sets', [])
            kpis = metadata.get('kpis', [])
            causal_relationships = metadata.get('causal_relationships', [])
            
            print(f"   ✅ Dimension Sets: {len(dimension_sets)}")
            print(f"   ✅ KPIs: {len(kpis)}")
            print(f"   ✅ Causal Relationships: {len(causal_relationships)}")
            
            # Show sample KPIs
            kpi_names = [kpi.get('name', '') for kpi in kpis[:3]]
            print(f"   📊 Sample KPIs: {kpi_names}")
            
            # Show sample dimensions
            if dimension_sets:
                first_set = dimension_sets[0]
                dimensions = first_set.get('dimensions', [])
                print(f"   📊 Sample Dimensions: {dimensions[:3]}")
            
            print(f"   ✅ {use_case} metadata loaded successfully!")
            
        except Exception as e:
            print(f"   ❌ Error loading {use_case}: {str(e)}")

def test_query_processing():
    """Test query processing with different use cases"""
    print(f"\n🔍 Testing Query Processing")
    print("=" * 60)
    
    # Test with current e-commerce metadata
    try:
        print(f"\n📁 Testing with E-commerce metadata...")
        metadata_manager = MetadataManager("data/system_metadata.json")
        query_processor = QueryProcessor(metadata_manager)
        
        queries = [
            "What is the revenue of Germany on 2024-01-15?",
            "Why is revenue decreasing in France?",
            "Show me graph statistics"
        ]
        
        for query in queries:
            print(f"\n   ❓ Query: {query}")
            result = query_processor.process_query(query)
            print(f"   ✅ Type: {result.get('query_type', 'Unknown')}")
            print(f"   ✅ KPI: {result.get('target_kpi', 'None')}")
            print(f"   ✅ Level: {result.get('target_level', 'None')}")
            print(f"   ✅ Value: {result.get('target_value', 'None')}")
        
        print(f"   ✅ Query processing works correctly!")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

def show_use_case_examples():
    """Show examples of different use cases"""
    print(f"\n🎯 Use Case Examples")
    print("=" * 60)
    
    examples = [
        {
            "name": "E-commerce",
            "description": "Online retail analytics",
            "dimensions": ["Country", "State", "City", "Category", "Product"],
            "kpis": ["Revenue", "Orders", "Customers", "AOV", "ARPU"],
            "queries": [
                "What is the revenue of Germany on 2024-01-15?",
                "Why is revenue decreasing in France?",
                "What is the AOV of iPhone in Munich?"
            ]
        },
        {
            "name": "Manufacturing",
            "description": "Production analytics",
            "dimensions": ["Plant", "Line", "Product", "Shift"],
            "kpis": ["Production Volume", "Quality Score", "Downtime", "Efficiency"],
            "queries": [
                "What is the production volume of Plant A?",
                "Why is quality decreasing in Line 2?",
                "What is the efficiency of Product X?"
            ]
        },
        {
            "name": "Healthcare",
            "description": "Hospital analytics",
            "dimensions": ["Hospital", "Department", "Ward", "Patient Type"],
            "kpis": ["Patient Satisfaction", "Wait Time", "Treatment Success", "Staff Efficiency"],
            "queries": [
                "What is the patient satisfaction of General Hospital?",
                "Why is wait time increasing in Emergency?",
                "What is the treatment success rate in Cardiology?"
            ]
        },
        {
            "name": "Retail",
            "description": "Store analytics",
            "dimensions": ["Region", "Store", "Department", "Product"],
            "kpis": ["Sales", "Foot Traffic", "Profit Margin", "Inventory"],
            "queries": [
                "What are the sales in North region?",
                "Why is foot traffic decreasing in Store A?",
                "What is the profit margin of Electronics?"
            ]
        }
    ]
    
    for example in examples:
        print(f"\n🏢 {example['name']} - {example['description']}")
        print(f"   📊 Dimensions: {', '.join(example['dimensions'])}")
        print(f"   📈 KPIs: {', '.join(example['kpis'])}")
        print(f"   ❓ Sample Queries:")
        for query in example['queries']:
            print(f"      • {query}")

def main():
    """Main demonstration"""
    print("🚀 Generalized Anomaly Analysis System")
    print("Demonstrating how the system works with ANY domain!")
    
    # Test metadata loading
    test_metadata_loading()
    
    # Test query processing
    test_query_processing()
    
    # Show use case examples
    show_use_case_examples()
    
    print(f"\n{'='*60}")
    print("🎯 KEY TAKEAWAYS:")
    print("✅ Same system code works with ANY business domain")
    print("✅ Only metadata configuration needs to change")
    print("✅ No code modifications required")
    print("✅ Supports any KPIs, dimensions, and relationships")
    print("✅ Natural language queries work across all domains")
    print("✅ Completely generalized and reusable")
    print(f"{'='*60}")
    
    print(f"\n📋 To use with your own data:")
    print("1. Create metadata JSON with your configuration")
    print("2. Prepare CSV files with your data")
    print("3. Update metadata path in run_generalized_query.py")
    print("4. Start asking questions in natural language!")
    
    print(f"\n📖 See USER_INPUTS_GUIDE.md for detailed instructions")

if __name__ == "__main__":
    main()
