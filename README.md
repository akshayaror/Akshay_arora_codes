# 🎯 Business Intelligence Anomaly Analysis System

A comprehensive, metadata-driven anomaly analysis system that provides business intelligence through graph-based root cause analysis and natural language insights.

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Key Features](#key-features)
- [Data Structure](#data-structure)
- [Query Types](#query-types)
- [Installation](#installation)
- [Usage](#usage)
- [Examples](#examples)
- [Technical Details](#technical-details)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This system is designed to provide business intelligence by analyzing anomalies in business metrics across multiple dimensions (country, state, city, category, product) and identifying root causes through sophisticated graph traversal algorithms.

### Core Capabilities

- **🔍 Information Retrieval**: Get current values and historical trends for any business metric
- **🎯 Root Cause Analysis**: Identify why metrics are declining through 3-hop graph traversal
- **⚠️ Anomaly Detection**: Detect and analyze anomalous behavior in business metrics
- **📊 System Overview**: Get comprehensive statistics about the business data
- **💡 Business Insights**: Generate actionable business recommendations using LLM

## 🏗️ System Architecture

### Components

```
anomaly_analyzer_clean/
├── src/
│   ├── core/
│   │   ├── metadata_manager.py      # Manages system configuration
│   │   ├── query_processor.py       # Processes natural language queries
│   │   └── simple_data_loader.py    # Loads data from various sources
│   ├── analyzers/
│   │   └── generalized_analyzer.py  # Core analysis engine with graph traversal
│   └── narrative_generator.py       # Generates business insights using LLM
├── data/
│   ├── system_metadata.json         # System configuration and relationships
│   └── generalized_graph.json       # Business data graph (170 nodes, 378 edges)
├── run_generalized_query.py         # Main entry point for queries
└── README.md                        # This documentation
```

### Data Flow

1. **Query Input** → Natural language query (e.g., "Why revenue of Germany is decreasing?")
2. **Query Processing** → Extract KPI, level, and value from query
3. **Graph Traversal** → 3-hop analysis to find root causes
4. **Data Extraction** → Extract relevant business data
5. **LLM Analysis** → Generate business insights using OpenAI GPT-3.5
6. **Output** → Comprehensive analysis with actionable recommendations

## ✨ Key Features

### 🎯 Multi-Dimensional Analysis
- **Geographic Levels**: Country → State → City
- **Product Levels**: Category → Product
- **Hybrid Hierarchies**: Country×Category, State×Product, etc.

### 🔍 Advanced Graph Traversal
- **3-Hop Analysis**: Comprehensive root cause identification
- **Causal Relationships**: Cause → Effect relationships between metrics
- **Hierarchical Relationships**: Parent → Child relationships
- **Hybrid Relationships**: Combined dimensional relationships

### 💡 Intelligent Business Insights
- **Specific Data**: Exact numerical values and percentage changes
- **Actionable Recommendations**: Business-focused suggestions
- **Clean Output**: No technical jargon, pure business intelligence

## 📊 Data Structure

### Graph Structure
- **170 Nodes**: Business metrics across all dimensions
- **378 Edges**: Relationships between nodes
- **Node Types**: KPI × Level × Value (e.g., `total_revenue_country_level_germany`)

### Node Properties
```json
{
  "id": "total_revenue_country_level_germany",
  "properties": {
    "kpi": "total_revenue",
    "level": "country_level", 
    "value": "Germany",
    "current_value": 59807.73,
    "historical_average": 51008.89,
    "kpi_values": [array of historical values],
    "anomaly": [array of anomaly flags]
  },
  "anomaly_stats": {
    "is_anomalous": true,
    "anomaly_percentage": 17.2,
    "mean": 51008.89,
    "std": 1234.56
  }
}
```

### Edge Types
- **Causal Relationships**: `num_orders → total_revenue`
- **Hierarchical Relationships**: `Germany → Berlin → Berlin City`
- **Hybrid Relationships**: `Germany×Smartphone → Germany×iPhone`

## 🔍 Query Types

### 1. Information Retrieval
**Query**: "What is the revenue of Germany?"
**Output**: Current value, historical average, percentage change, business insights

### 2. Root Cause Analysis  
**Query**: "Why revenue of Germany is decreasing?"
**Output**: 
- Complete traversal results (Hop 1, 2, 3)
- Final root causes with specific data
- Intermediate root causes
- Business insights and recommendations

### 3. Anomaly Detection
**Query**: "Is revenue of Berlin anomalous?"
**Output**: Anomaly status, impact analysis, recommendations

### 4. System Overview
**Query**: "Show me graph statistics"
**Output**: System statistics, node counts by level, business insights

## 🚀 Installation

### Prerequisites
- Python 3.8+
- OpenAI API key
- Required packages: `openai`, `pandas`, `json`, `os`, `re`, `collections`

### Setup
```bash
# Clone or navigate to project directory
cd anomaly_analyzer_clean

# Install dependencies
pip install openai pandas

# Set OpenAI API key
export OPENAI_API_KEY="your-api-key-here"
```

## 📖 Usage

### Basic Usage
```bash
python run_generalized_query.py "What is the revenue of Germany?"
```

### Query Examples

#### Information Retrieval
```bash
python run_generalized_query.py "What is the revenue of Germany?"
python run_generalized_query.py "What is the revenue of Paris?"
python run_generalized_query.py "What is the AOV of Berlin?"
```

#### Root Cause Analysis
```bash
python run_generalized_query.py "Why revenue of Germany is decreasing?"
python run_generalized_query.py "Why revenue of Paris is decreasing?"
python run_generalized_query.py "Why AOV of Berlin is declining?"
```

#### Anomaly Detection
```bash
python run_generalized_query.py "Is revenue of Berlin anomalous?"
python run_generalized_query.py "Is AOV of Munich anomalous?"
```

#### System Overview
```bash
python run_generalized_query.py "Show me graph statistics"
```

## 📊 Examples

### Root Cause Analysis Output
```
🔍 Processing query: Why revenue of Germany is decreasing?
Query processed successfully!
Query Type: ROOT_CAUSE
Target KPI: total_revenue
Target Level: country_level
Target Value: Germany

Looking for node: total_revenue_country_level_germany
🎯 Analyzing: total_revenue for Germany at country_level

🎯 ROOT CAUSE ANALYSIS RESULTS:
   Final Root Causes Found: 12
   Intermediate Root Causes Found: 49

📋 FINAL ROOT CAUSES:
   1. num_orders in Berlin City: +0.7% change (Current: 82.82, Avg: 82.24)
   2. num_orders in Munich: -0.3% change (Current: 83.78, Avg: 84.02)
   3. num_orders in Nuremberg: +2.0% change (Current: 86.23, Avg: 84.53)
   4. aov in Berlin City: -1.4% change (Current: 62.60, Avg: 63.48)
   5. aov in Munich: +9.8% change (Current: 69.68, Avg: 63.47)
   ...

📋 INTERMEDIATE ROOT CAUSES:
   1. num_customers in Germany: -13.8% change (Current: 826.92, Avg: 959.75)
   2. total_revenue in Germany: +17.2% change (Current: 59807.73, Avg: 51008.89)
   ...

💡 BUSINESS INSIGHTS:
The total revenue of Germany is decreasing mainly because the number of orders in Munich has decreased by 0.3%. This matters to your business because Munich is a significant market contributing to overall revenue. To address this decline, consider focusing on targeted marketing campaigns in Munich to attract more customers and increase sales.
```

### Information Retrieval Output
```
🔍 Processing query: What is the revenue of Germany?
Query processed successfully!
Query Type: INFO_RETRIEVAL
Target KPI: total_revenue
Target Level: country_level
Target Value: Germany

Looking for node: total_revenue_country_level_germany
The current total revenue of Germany is 59807.73. This is higher than the historical average of 51008.89. This increase in revenue is a positive sign for your business as it indicates growth and potential opportunities in the German market.

To capitalize on this growth, consider investing more resources in Germany, such as increasing marketing efforts, expanding product offerings tailored to the German market, or strengthening partnerships with local businesses.
```

## 🔧 Technical Details

### Graph Traversal Algorithm

#### 3-Hop Analysis
1. **Hop 1**: Direct neighbors of target node
2. **Hop 2**: Neighbors of Hop 1 nodes
3. **Hop 3**: Neighbors of Hop 2 nodes

#### Root Cause Classification
- **Final Root Causes**: Anomalous nodes at Hop 3 or nodes that directly impact the target
- **Intermediate Root Causes**: Anomalous nodes at Hop 1 and Hop 2 that don't qualify as final

#### Traversal Types
- **Causal**: Direct cause → effect relationships
- **Hierarchical**: Parent → child relationships
- **Hybrid**: Combined dimensional relationships

### LLM Integration
- **Model**: OpenAI GPT-3.5-turbo
- **Role**: Senior business consultant
- **Output**: Clean, actionable business insights
- **Format**: No technical jargon, business-focused recommendations

### Data Processing
- **Node Conversion**: Raw graph data → Analyzer format
- **Anomaly Detection**: Based on `kpi_name_anomaly` columns
- **Statistical Analysis**: Mean, std, percentage changes
- **Edge Format Handling**: Supports both `source/target` and `outV/inV` formats

## 🛠️ Troubleshooting

### Common Issues

#### 1. "Node not found" Error
**Cause**: Incorrect node ID mapping
**Solution**: Check the `map_to_node_id` function in `run_generalized_query.py`

#### 2. "No root causes found" 
**Cause**: No anomalous nodes in traversal path
**Solution**: This is correct behavior - the system only reports actual root causes

#### 3. LLM Fallback Response
**Cause**: OpenAI API issues or data structure mismatch
**Solution**: Check API key, network connection, and data structure

#### 4. Import Errors
**Cause**: Missing dependencies or path issues
**Solution**: Install required packages and check Python path

### Debug Commands
```bash
# Test basic functionality
python run_generalized_query.py "What is the revenue of Germany?"

# Test root cause analysis
python run_generalized_query.py "Why revenue of Germany is decreasing?"

# Test system overview
python run_generalized_query.py "Show me graph statistics"
```

## 📈 Business Value

### Key Benefits
1. **🔍 Data-Driven Insights**: Based on actual business data, not assumptions
2. **🎯 Specific Root Causes**: Identifies exact factors causing issues
3. **💡 Actionable Recommendations**: Provides specific business actions
4. **📊 Multi-Dimensional Analysis**: Covers all business dimensions
5. **🚀 Scalable Architecture**: Easy to extend with new KPIs and dimensions

### Use Cases
- **Revenue Analysis**: Identify why revenue is declining in specific markets
- **Performance Monitoring**: Track anomalies across business metrics
- **Strategic Planning**: Understand factors affecting business performance
- **Operational Optimization**: Focus resources on high-impact areas

## 🔮 Future Enhancements

### Planned Features
- **Real-time Data Integration**: Connect to live data sources
- **Advanced ML Models**: Enhanced anomaly detection algorithms
- **Interactive Dashboard**: Web-based visualization interface
- **Custom Dimensions**: User-defined business dimensions
- **Predictive Analytics**: Forecast future anomalies and trends

### Extensibility
- **New KPIs**: Easy to add new business metrics
- **New Dimensions**: Support for additional business dimensions
- **Custom Relationships**: User-defined causal and hierarchical relationships
- **Multiple Data Sources**: Support for various data formats and sources

---

## 📞 Support

For issues, questions, or contributions:
1. Check the troubleshooting section above
2. Review the technical documentation
3. Test with the provided examples
4. Ensure all dependencies are installed correctly

**The system is designed to provide immediate business value through intelligent anomaly analysis and actionable insights.** 🎯
