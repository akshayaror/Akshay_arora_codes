# 🕸️ Graph Structure Documentation

## Overview

The Business Intelligence Anomaly Analysis System uses a sophisticated graph-based architecture to model business metrics, their relationships, and hierarchical structures. The graph enables advanced analytics including root cause analysis, anomaly detection, and information retrieval across multiple dimensions.

## 📊 Graph Architecture

### Graph Statistics
- **Total Nodes**: ~170 nodes
- **Total Edges**: ~378 edges
- **Node Types**: KPI × Level × Value combinations
- **Edge Types**: Causal relationships, Hierarchical relationships, Hybrid relationships

## 🏗️ Node Structure

### Node ID Format
```
{kpi}_{level}_{value}
```

**Examples:**
- `total_revenue_country_level_Germany`
- `num_customers_city_level_Paris`
- `aov_category_level_Smartphone`

### Node Properties

#### Core Properties
```json
{
  "id": "total_revenue_country_level_Germany",
  "properties": {
    "kpi": "total_revenue",           // Key Performance Indicator
    "level": "country_level",         // Hierarchical level
    "value": "Germany",               // Dimension value
    "kpi_values": [array],            // Historical time series data
    "current_value": 35249.97,        // Most recent value
    "historical_average": 35959.06,   // Average of historical values
    "anomaly": [array],               // Anomaly flags (0/1) for each time period
    "time": [array]                   // Time periods (dates)
  }
}
```

#### Anomaly Statistics
```json
{
  "anomaly_stats": {
    "is_anomalous": true,
    "anomaly_percentage": 17.2,
    "anomaly_score": 0.85,
    "trend": "decreasing",
    "change_percentage": -2.0
  }
}
```

## 🔗 Edge Structure

### Edge Types

#### 1. Causal Relationships (`causal`)
**Direction**: Effect → Cause
**Purpose**: Represents cause-and-effect relationships between KPIs

```json
{
  "source": "total_revenue_country_level_Germany",
  "target": "num_orders_country_level_Germany",
  "label": "causal",
  "properties": {
    "relationship_type": "direct_cause",
    "strength": 0.85
  }
}
```

**Causal Graph Structure:**
```
num_customers → num_orders → total_revenue
aov → total_revenue
total_revenue → arpu
num_customers → arpu
total_revenue → aov
num_orders → aov
```

#### 2. Hierarchical Relationships (`parent_child`)
**Direction**: Parent → Child
**Purpose**: Represents hierarchical drill-down relationships

```json
{
  "source": "total_revenue_country_level_Germany",
  "target": "total_revenue_state_level_Bavaria",
  "label": "parent_child",
  "properties": {
    "hierarchy_type": "geographic",
    "parent_level": "country_level",
    "child_level": "state_level"
  }
}
```

#### 3. Hybrid Relationships (`hybrid`)
**Direction**: Parent → Child
**Purpose**: Represents cross-dimensional relationships

```json
{
  "source": "total_revenue_country_level_Germany",
  "target": "total_revenue_Country*Category_Germany*Smartphone",
  "label": "hybrid",
  "properties": {
    "hierarchy_type": "cross_dimensional",
    "dimensions": ["country_level", "category_level"]
  }
}
```

## 🏛️ Hierarchical Structure

### Dimension Sets

#### Set 1: Geographic Hierarchy
```
Country → State → City
├── Germany
│   ├── Bavaria
│   │   ├── Munich
│   │   └── Nuremberg
│   └── Berlin
│       └── Berlin
└── France
    ├── Ile-de-France
    │   └── Paris
    └── Provence
        └── Marseille
```

#### Set 2: Product Hierarchy
```
Category → Product
├── Smartphone
│   ├── iPhone
│   └── Galaxy
└── Laptop
    ├── MacBook
    └── ThinkPad
```

### Hybrid Hierarchies

#### Country × Category
- `Germany*Smartphone`
- `Germany*Laptop`
- `France*Smartphone`
- `France*Laptop`

#### Country × Product
- `Germany*Galaxy`
- `Germany*iPhone`
- `France*Galaxy`
- `France*iPhone`

#### State × Product
- `Bavaria*Galaxy`
- `Bavaria*iPhone`
- `Berlin*Galaxy`
- `Berlin*iPhone`
- `Ile-de-France*Galaxy`
- `Ile-de-France*iPhone`
- `Provence*Galaxy`
- `Provence*iPhone`

#### City × Product
- `Munich*Galaxy`
- `Munich*iPhone`
- `Nuremberg*Galaxy`
- `Nuremberg*iPhone`
- `Berlin*Galaxy`
- `Berlin*iPhone`
- `Paris*Galaxy`
- `Paris*iPhone`
- `Marseille*Galaxy`
- `Marseille*iPhone`

## 📈 KPI Structure

### Available KPIs
1. **total_revenue** - Total revenue generated
2. **num_customers** - Number of customers
3. **num_orders** - Number of orders placed
4. **arpu** - Average Revenue Per User
5. **aov** - Average Order Value

### KPI Relationships
```
num_customers → num_orders → total_revenue
aov → total_revenue
total_revenue → arpu
num_customers → arpu
total_revenue → aov
num_orders → aov
```

## 🎯 Graph Traversal Patterns

### 3-Hop Analysis
Used for root cause analysis:

1. **Hop 1**: Direct neighbors of target node
   - Causal relationships (effect → cause)
   - Hierarchical relationships (parent → child)

2. **Hop 2**: Neighbors of Hop 1 nodes
   - Extended causal chain
   - Sibling relationships

3. **Hop 3**: Neighbors of Hop 2 nodes
   - Root causes
   - Distant influences

### Traversal Examples

#### Root Cause Analysis
```
Query: "Why is revenue decreasing in Germany?"

Hop 1: total_revenue_country_level_Germany
├── num_orders_country_level_Germany (causal)
├── aov_country_level_Germany (causal)
├── total_revenue_state_level_Bavaria (hierarchical)
└── total_revenue_state_level_Berlin (hierarchical)

Hop 2: num_orders_country_level_Germany
├── num_customers_country_level_Germany (causal)
└── num_orders_state_level_Bavaria (hierarchical)

Hop 3: num_customers_country_level_Germany
└── num_customers_city_level_Munich (hierarchical)
```

## 🔍 Query Processing

### Query Types

#### 1. Information Retrieval
- **Pattern**: "What is the {kpi} of {value}?"
- **Example**: "What is the revenue of Germany?"
- **Traversal**: Direct node lookup

#### 2. Root Cause Analysis
- **Pattern**: "Why is {kpi} {trend} in {value}?"
- **Example**: "Why is revenue decreasing in Berlin?"
- **Traversal**: 3-hop analysis with anomaly detection

#### 3. Anomaly Detection
- **Pattern**: "Is {kpi} anomalous in {value}?"
- **Example**: "Is AOV anomalous in Munich?"
- **Traversal**: Anomaly score calculation

#### 4. System Overview
- **Pattern**: "Show me graph statistics"
- **Example**: "What data is available?"
- **Traversal**: Graph-wide statistics

### Query Processing Flow
```
1. Natural Language Query
   ↓
2. Query Classification
   ↓
3. Entity Extraction (KPI, Level, Value)
   ↓
4. Node ID Mapping
   ↓
5. Graph Traversal
   ↓
6. Data Extraction
   ↓
7. Analysis & Insights
   ↓
8. LLM Narrative Generation
```

## 📊 Data Sources

### CSV Files
- `country_level.csv` - Country-level aggregations
- `state_level.csv` - State-level aggregations
- `city_level.csv` - City-level aggregations
- `category_level.csv` - Category-level aggregations
- `product_level.csv` - Product-level aggregations

### Metadata Files
- `system_metadata.json` - System configuration
- `generalized_graph.json` - Complete graph data
- `janusgraph_data.json` - JanusGraph format data

## 🛠️ Technical Implementation

### Graph Storage
- **Primary**: JSON format for analysis
- **Secondary**: JanusGraph for graph database operations
- **Backup**: CSV files for raw data

### Analysis Engine
- **Traversal**: Custom 3-hop algorithm
- **Anomaly Detection**: Statistical analysis with thresholds
- **Narrative Generation**: OpenAI GPT integration

### Performance Optimizations
- **Indexing**: Node ID-based lookups
- **Caching**: Frequently accessed node data
- **Batch Processing**: Multiple query handling

## 🔧 Configuration

### System Metadata Structure
```json
{
  "dimension_sets": [...],
  "hybrid_hierarchies": [...],
  "kpis": [...],
  "causal_relationships": [...],
  "anomaly_thresholds": {...}
}
```

### Anomaly Detection Parameters
- **Threshold**: 2.0 standard deviations
- **Window Size**: 10 time periods
- **Trend Analysis**: Linear regression

## 📝 Usage Examples

### Node Creation
```python
node = {
    "id": "total_revenue_country_level_Germany",
    "properties": {
        "kpi": "total_revenue",
        "level": "country_level",
        "value": "Germany",
        "kpi_values": [35249.97, 35959.06, ...],
        "current_value": 35249.97,
        "historical_average": 35959.06,
        "anomaly": [1, 1, 0, 1, ...],
        "time": ["2024-01-01", "2024-01-08", ...]
    }
}
```

### Edge Creation
```python
edge = {
    "source": "total_revenue_country_level_Germany",
    "target": "num_orders_country_level_Germany",
    "label": "causal",
    "properties": {
        "relationship_type": "direct_cause",
        "strength": 0.85
    }
}
```

### Graph Traversal
```python
# 3-hop analysis
hop1 = get_neighbors(target_node, max_hops=1)
hop2 = get_neighbors(hop1_nodes, max_hops=1)
hop3 = get_neighbors(hop2_nodes, max_hops=1)

# Anomaly detection
anomalous_nodes = filter_anomalous(hop3_nodes)
root_causes = classify_root_causes(anomalous_nodes)
```

## 🎯 Best Practices

### Node Naming
- Use consistent naming convention: `{kpi}_{level}_{value}`
- Preserve case sensitivity for values
- Handle special characters in values

### Edge Creation
- Maintain consistent directionality
- Include relationship metadata
- Validate edge existence before creation

### Performance
- Use indexed lookups for node access
- Implement caching for frequently accessed data
- Optimize traversal algorithms for large graphs

### Maintenance
- Regular graph validation
- Data consistency checks
- Performance monitoring
- Backup and recovery procedures

---

*This documentation provides a comprehensive overview of the graph structure used in the Business Intelligence Anomaly Analysis System. For implementation details, refer to the source code in the `src/` directory.*
