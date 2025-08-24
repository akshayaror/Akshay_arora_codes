#!/usr/bin/env python3
"""
Basic Usage Example for Anomaly Analyzer
Demonstrates how to use the core functionality.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import AnomalyAnalyzer


def main():
    """Demonstrate basic usage of the Anomaly Analyzer."""
    
    print("🚀 Anomaly Analyzer - Basic Usage Example")
    print("=" * 50)
    
    # Initialize the analyzer
    print("📊 Initializing analyzer...")
    analyzer = AnomalyAnalyzer("data/system_metadata.json")
    print("✅ Analyzer initialized")
    
    # Example queries
    example_queries = [
        "What is the revenue of Germany?",
        "Why is revenue decreasing in Berlin?",
        "Is AOV anomalous in Munich?",
        "Show me customer numbers for smartphones"
    ]
    
    print("\n🔍 Processing example queries:")
    print("-" * 30)
    
    for i, query in enumerate(example_queries, 1):
        print(f"\n{i}. Query: {query}")
        print("-" * 20)
        
        try:
            result = analyzer.process_query(query)
            
            if result["error"]:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✅ Query Type: {result['query_info']['query_type']}")
                print(f"🎯 Target KPI: {result['query_info']['target_kpi']}")
                print(f"📍 Target Level: {result['query_info']['target_level']}")
                print(f"🏷️ Target Value: {result['query_info']['target_value']}")
                
                if result["results"]:
                    print("\n📈 Results:")
                    if isinstance(result["results"], dict):
                        for key, value in result["results"].items():
                            print(f"  {key}: {value}")
                    else:
                        print(f"  {result['results']}")
                        
        except Exception as e:
            print(f"❌ Exception: {e}")
    
    # Get graph data
    print("\n🕸️ Getting graph data...")
    try:
        graph_data = analyzer.get_graph_data()
        if "error" in graph_data:
            print(f"❌ Graph error: {graph_data['error']}")
        else:
            print(f"✅ Graph loaded with {len(graph_data.get('nodes', []))} nodes")
            print(f"✅ Graph loaded with {len(graph_data.get('edges', []))} edges")
    except Exception as e:
        print(f"❌ Graph exception: {e}")
    
    # Get metadata
    print("\n📋 Getting system metadata...")
    try:
        metadata = analyzer.get_metadata()
        print(f"✅ Metadata loaded with {len(metadata.get('kpis', []))} KPIs")
        print(f"✅ Metadata loaded with {len(metadata.get('dimensions', {}))} dimension sets")
    except Exception as e:
        print(f"❌ Metadata exception: {e}")
    
    print("\n🎉 Basic usage example completed!")


if __name__ == "__main__":
    main()
