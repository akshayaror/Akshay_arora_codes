#!/usr/bin/env python3
"""
Demo Queries for Anomaly Analyzer
Shows different types of queries and their results.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import AnomalyAnalyzer


def demo_queries():
    """Demonstrate various query types."""
    
    print("🚀 Anomaly Analyzer - Query Demo")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = AnomalyAnalyzer("data/system_metadata.json")
    
    # Demo queries
    queries = [
        {
            "query": "What is the revenue of Germany?",
            "type": "Information Retrieval",
            "description": "Get current revenue data for Germany"
        },
        {
            "query": "Why is revenue decreasing in Berlin?",
            "type": "Root Cause Analysis", 
            "description": "Find root causes for revenue decline in Berlin"
        },
        {
            "query": "Is AOV anomalous in Munich?",
            "type": "Anomaly Check",
            "description": "Check if Average Order Value is unusual in Munich"
        },
        {
            "query": "Show me customer numbers for smartphones",
            "type": "Information Retrieval",
            "description": "Get customer data for smartphone category"
        },
        {
            "query": "What's causing the drop in orders?",
            "type": "Root Cause Analysis",
            "description": "Find root causes for order decline"
        }
    ]
    
    for i, query_info in enumerate(queries, 1):
        print(f"\n{i}. {query_info['type']}: {query_info['query']}")
        print(f"   Description: {query_info['description']}")
        print("-" * 60)
        
        try:
            result = analyzer.process_query(query_info['query'])
            
            if result["error"]:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✅ Query Type: {result['query_info']['query_type']}")
                print(f"🎯 Target: {result['query_info']['target_kpi']} in {result['query_info']['target_value']}")
                
                if result["results"]:
                    if isinstance(result["results"], dict):
                        # Show key information
                        if "node_id" in result["results"]:
                            print(f"📊 Node ID: {result['results']['node_id']}")
                        
                        if "properties" in result["results"]:
                            props = result["results"]["properties"]
                            if "current_value" in props:
                                print(f"💰 Current Value: {props['current_value']:,.2f}")
                            if "historical_average" in props:
                                print(f"📈 Historical Average: {props['historical_average']:,.2f}")
                        
                        if "anomaly_stats" in result["results"]:
                            stats = result["results"]["anomaly_stats"]
                            if "is_anomalous" in stats:
                                status = "🚨 Anomalous" if stats["is_anomalous"] else "✅ Normal"
                                print(f"📊 Status: {status}")
                        
                        if "final_root_causes" in result["results"]:
                            causes = result["results"]["final_root_causes"]
                            print(f"🔍 Final Root Causes: {len(causes)} found")
                            for j, cause in enumerate(causes[:3], 1):  # Show first 3
                                if "properties" in cause and "kpi" in cause["properties"]:
                                    print(f"   {j}. {cause['properties']['kpi']} in {cause['properties']['value']}")
                        
                        if "intermediate_root_causes" in result["results"]:
                            causes = result["results"]["intermediate_root_causes"]
                            print(f"🔗 Intermediate Root Causes: {len(causes)} found")
                        
                        if "narratives" in result["results"]:
                            narratives = result["results"]["narratives"]
                            print(f"📝 Narratives: {len(narratives)} generated")
                            if narratives:
                                print(f"   💡 {narratives[0][:100]}...")
                    else:
                        print(f"📊 Results: {result['results']}")
                        
        except Exception as e:
            print(f"❌ Exception: {e}")
    
    print("\n🎉 Demo completed!")
    print("\n💡 Try these commands:")
    print("   python main.py --query 'your query here'")
    print("   python main.py --ui")
    print("   make ui")


if __name__ == "__main__":
    demo_queries()
