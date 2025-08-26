#!/usr/bin/env python3
"""
Interactive Query Interface for Anomaly Analyzer
Allows users to enter queries continuously and get results
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from run_generalized_query import GeneralizedQueryRunner

def print_welcome():
    """Print welcome message and usage instructions"""
    print("🎯 Business Intelligence Anomaly Analysis System")
    print("=" * 60)
    print("🔍 Query Types Supported:")
    print("  • Information Retrieval: 'What is the revenue of Germany?'")
    print("  • Root Cause Analysis: 'Why is revenue decreasing in Berlin?'")
    print("  • Anomaly Detection: 'Is AOV anomalous in Munich?'")
    print("  • System Overview: 'Show me graph statistics'")
    print("=" * 60)
    print("💡 Example Queries:")
    print("  • What is the revenue of Germany?")
    print("  • Why is revenue decreasing in Paris?")
    print("  • Is AOV anomalous in Berlin?")
    print("  • Show me customer numbers for smartphones")
    print("  • What's causing the drop in orders?")
    print("=" * 60)
    print("❓ Type 'help' for more examples, 'quit' to exit")
    print("=" * 60)

def print_help():
    """Print help information"""
    print("\n📚 HELP - Available Query Types:")
    print("-" * 40)
    print("1. Information Retrieval:")
    print("   • What is the revenue of Germany?")
    print("   • What is the AOV of Berlin?")
    print("   • Show me customer numbers for smartphones")
    print()
    print("2. Root Cause Analysis:")
    print("   • Why is revenue decreasing in Berlin?")
    print("   • Why is AOV declining in Munich?")
    print("   • What's causing the drop in orders?")
    print()
    print("3. Anomaly Detection:")
    print("   • Is revenue anomalous in Paris?")
    print("   • Is AOV anomalous in Munich?")
    print("   • Is customer count anomalous in Germany?")
    print()
    print("4. System Overview:")
    print("   • Show me graph statistics")
    print("   • What data is available?")
    print()
    print("5. Available Locations:")
    print("   • Countries: Germany, France")
    print("   • States: Bavaria, Berlin, Ile-de-France, Provence")
    print("   • Cities: Munich, Nuremberg, Berlin, Paris, Marseille")
    print()
    print("6. Available KPIs:")
    print("   • total_revenue, num_customers, num_orders, arpu, aov")
    print()
    print("7. Available Categories:")
    print("   • Smartphone, Tablet")
    print()
    print("8. Available Products:")
    print("   • iPhone, Galaxy (Smartphones)")
    print("   • iPad, Galaxy Tab (Tablets)")

def main():
    """Main interactive loop"""
    print_welcome()
    
    # Initialize the query runner
    try:
        runner = GeneralizedQueryRunner()
        print("✅ System initialized successfully!")
    except Exception as e:
        print(f"❌ Error initializing system: {e}")
        print("Make sure all data files are in the data/ directory")
        return
    
    print("\n🚀 Ready to process queries!")
    print("-" * 40)
    
    while True:
        try:
            # Get user input
            query = input("\n🔍 Enter your query (or 'help'/'quit'): ").strip()
            
            # Handle special commands
            if query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Thanks for using the Anomaly Analyzer!")
                break
            elif query.lower() in ['help', 'h']:
                print_help()
                continue
            elif not query:
                print("❌ Please enter a query or type 'help' for examples")
                continue
            
            # Process the query
            print(f"\n🔍 Processing: {query}")
            print("-" * 50)
            
            runner.run_query(query)
            
            print("-" * 50)
            print("✅ Query completed!")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Thanks for using the Anomaly Analyzer!")
            break
        except Exception as e:
            print(f"\n❌ Error processing query: {e}")
            print("💡 Try a different query or type 'help' for examples")

if __name__ == "__main__":
    main()
