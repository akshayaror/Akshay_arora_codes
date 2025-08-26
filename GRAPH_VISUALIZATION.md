# 🎨 Graph Visualization Guide

## 📊 Graph Overview Visualization

```
                    🕸️ BUSINESS INTELLIGENCE GRAPH
                    ===============================

                    📈 KPIs (5 types)
                    ├── total_revenue
                    ├── num_customers  
                    ├── num_orders
                    ├── arpu
                    └── aov

                    🌍 Geographic Hierarchy
                    ├── Country (2)
                    │   ├── Germany
                    │   └── France
                    ├── State (4)
                    │   ├── Bavaria, Berlin
                    │   └── Ile-de-France, Provence
                    └── City (5)
                        ├── Munich, Nuremberg, Berlin
                        └── Paris, Marseille

                    📱 Product Hierarchy
                    ├── Category (2)
                    │   ├── Smartphone
                    │   └── Laptop
                    └── Product (4)
                        ├── iPhone, Galaxy
                        └── MacBook, ThinkPad
```

## 🔗 Relationship Types Visualization

### 1. Causal Relationships (Effect → Cause)
```
total_revenue ←── num_orders ←── num_customers
     ↑              ↑
     │              │
    aov ←───────────┘
     ↓
    arpu
```

### 2. Hierarchical Relationships (Parent → Child)
```
Country Level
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

### 3. Hybrid Relationships (Cross-Dimensional)
```
Country × Category
├── Germany*Smartphone
├── Germany*Laptop
├── France*Smartphone
└── France*Laptop

Country × Product
├── Germany*Galaxy
├── Germany*iPhone
├── France*Galaxy
└── France*iPhone
```

## 🎯 Node Structure Visualization

### Node ID Pattern
```
┌─────────────────────────────────────────────────────────┐
│                    NODE ID STRUCTURE                    │
├─────────────────────────────────────────────────────────┤
│  {kpi}_{level}_{value}                                 │
│                                                         │
│  Examples:                                              │
│  ├── total_revenue_country_level_Germany               │
│  ├── num_customers_city_level_Paris                    │
│  ├── aov_category_level_Smartphone                     │
│  └── arpu_Country*Product_Germany*Galaxy               │
└─────────────────────────────────────────────────────────┘
```

### Node Properties Structure
```
┌─────────────────────────────────────────────────────────┐
│                    NODE PROPERTIES                      │
├─────────────────────────────────────────────────────────┤
│  {                                                      │
│    "id": "total_revenue_country_level_Germany",        │
│    "properties": {                                      │
│      "kpi": "total_revenue",                           │
│      "level": "country_level",                         │
│      "value": "Germany",                               │
│      "kpi_values": [35249.97, 35959.06, ...],         │
│      "current_value": 35249.97,                       │
│      "historical_average": 35959.06,                  │
│      "anomaly": [1, 1, 0, 1, ...],                    │
│      "time": ["2024-01-01", "2024-01-08", ...]        │
│    }                                                   │
│  }                                                     │
└─────────────────────────────────────────────────────────┘
```

## 🔍 Graph Traversal Visualization

### 3-Hop Analysis Example
```
Query: "Why is revenue decreasing in Germany?"

Target Node: total_revenue_country_level_Germany

┌─────────────────────────────────────────────────────────┐
│                        HOP 1                           │
├─────────────────────────────────────────────────────────┤
│  Direct Neighbors:                                     │
│  ├── num_orders_country_level_Germany (causal)        │
│  ├── aov_country_level_Germany (causal)               │
│  ├── total_revenue_state_level_Bavaria (hierarchical) │
│  └── total_revenue_state_level_Berlin (hierarchical)  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                        HOP 2                           │
├─────────────────────────────────────────────────────────┤
│  Neighbors of Hop 1:                                   │
│  ├── num_customers_country_level_Germany (causal)     │
│  ├── num_orders_state_level_Bavaria (hierarchical)    │
│  ├── num_orders_state_level_Berlin (hierarchical)     │
│  └── aov_state_level_Bavaria (hierarchical)           │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                        HOP 3                           │
├─────────────────────────────────────────────────────────┤
│  Root Causes:                                          │
│  ├── num_customers_city_level_Munich (hierarchical)   │
│  ├── num_customers_city_level_Nuremberg (hierarchical)│
│  ├── num_orders_city_level_Munich (hierarchical)      │
│  └── aov_city_level_Berlin (hierarchical)             │
└─────────────────────────────────────────────────────────┘
```

## 📊 Edge Structure Visualization

### Edge Types
```
┌─────────────────────────────────────────────────────────┐
│                      EDGE TYPES                         │
├─────────────────────────────────────────────────────────┤
│  1. CAUSAL (Effect → Cause)                            │
│     total_revenue → num_orders                          │
│     total_revenue → aov                                 │
│                                                         │
│  2. HIERARCHICAL (Parent → Child)                      │
│     country_level → state_level                         │
│     state_level → city_level                            │
│                                                         │
│  3. HYBRID (Cross-Dimensional)                         │
│     country_level → Country*Category                    │
│     Country*Category → Country*Product                  │
└─────────────────────────────────────────────────────────┘
```

### Edge Properties
```
┌─────────────────────────────────────────────────────────┐
│                    EDGE PROPERTIES                      │
├─────────────────────────────────────────────────────────┤
│  Causal Edge:                                          │
│  {                                                     │
│    "source": "total_revenue_country_level_Germany",   │
│    "target": "num_orders_country_level_Germany",      │
│    "label": "causal",                                  │
│    "properties": {                                     │
│      "relationship_type": "direct_cause",             │
│      "strength": 0.85                                 │
│    }                                                  │
│  }                                                     │
│                                                         │
│  Hierarchical Edge:                                    │
│  {                                                     │
│    "source": "total_revenue_country_level_Germany",   │
│    "target": "total_revenue_state_level_Bavaria",     │
│    "label": "parent_child",                           │
│    "properties": {                                     │
│      "hierarchy_type": "geographic",                  │
│      "parent_level": "country_level",                 │
│      "child_level": "state_level"                     │
│    }                                                  │
│  }                                                     │
└─────────────────────────────────────────────────────────┘
```

## 🏛️ Complete Hierarchy Visualization

### Geographic Hierarchy
```
                    🌍 GEOGRAPHIC HIERARCHY
                    =======================

                    Countries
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

                    Node Count: 11 locations
                    Edge Count: 10 parent-child relationships
```

### Product Hierarchy
```
                    📱 PRODUCT HIERARCHY
                    =====================

                    Categories
                    ├── Smartphone
                    │   ├── iPhone
                    │   └── Galaxy
                    └── Laptop
                        ├── MacBook
                        └── ThinkPad

                    Node Count: 6 products
                    Edge Count: 4 parent-child relationships
```

### Hybrid Hierarchies
```
                    🔀 HYBRID HIERARCHIES
                    ======================

                    Country × Category
                    ├── Germany*Smartphone
                    ├── Germany*Laptop
                    ├── France*Smartphone
                    └── France*Laptop

                    Country × Product
                    ├── Germany*Galaxy
                    ├── Germany*iPhone
                    ├── France*Galaxy
                    └── France*iPhone

                    State × Product
                    ├── Bavaria*Galaxy, Bavaria*iPhone
                    ├── Berlin*Galaxy, Berlin*iPhone
                    ├── Ile-de-France*Galaxy, Ile-de-France*iPhone
                    └── Provence*Galaxy, Provence*iPhone

                    City × Product
                    ├── Munich*Galaxy, Munich*iPhone
                    ├── Nuremberg*Galaxy, Nuremberg*iPhone
                    ├── Berlin*Galaxy, Berlin*iPhone
                    ├── Paris*Galaxy, Paris*iPhone
                    └── Marseille*Galaxy, Marseille*iPhone
```

## 📈 KPI Relationships Visualization

### Causal Chain
```
                    📊 KPI CAUSAL CHAIN
                    ====================

                    num_customers
                           ↓
                    num_orders
                           ↓
                    total_revenue
                           ↓
                    arpu

                    aov ────┘
                           ↓
                    total_revenue
                           ↓
                    aov
```

### KPI × Level Matrix
```
                    📊 KPI × LEVEL MATRIX
                    =====================

                    KPIs: total_revenue, num_customers, num_orders, arpu, aov
                    Levels: country, state, city, category, product, hybrid

                    ┌─────────────┬─────────┬─────────┬─────────┬─────────┬─────────┐
                    │     KPI     │ Country │  State  │  City   │Category │ Product │
                    ├─────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
                    │total_revenue│    ✓    │    ✓    │    ✓    │    ✓    │    ✓    │
                    ├─────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
                    │num_customers│    ✓    │    ✓    │    ✓    │    ✓    │    ✓    │
                    ├─────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
                    │ num_orders  │    ✓    │    ✓    │    ✓    │    ✓    │    ✓    │
                    ├─────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
                    │    arpu     │    ✓    │    ✓    │    ✓    │    ✓    │    ✓    │
                    ├─────────────┼─────────┼─────────┼─────────┼─────────┼─────────┤
                    │     aov     │    ✓    │    ✓    │    ✓    │    ✓    │    ✓    │
                    └─────────────┴─────────┴─────────┴─────────┴─────────┴─────────┘

                    Total Nodes: ~170 (5 KPIs × ~34 levels/values)
```

## 🔍 Query Processing Visualization

### Query Flow
```
                    🔍 QUERY PROCESSING FLOW
                    =========================

    Natural Language Query
           ↓
    "What is the revenue of Germany?"
           ↓
    Query Classification
           ↓
    INFO_RETRIEVAL
           ↓
    Entity Extraction
           ↓
    KPI: total_revenue
    Level: country_level
    Value: Germany
           ↓
    Node ID Mapping
           ↓
    total_revenue_country_level_Germany
           ↓
    Graph Lookup
           ↓
    Data Extraction
           ↓
    Analysis & Insights
           ↓
    LLM Narrative Generation
           ↓
    Final Output
```

### Query Types Matrix
```
                    🔍 QUERY TYPES MATRIX
                    ======================

    ┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
    │  Query Type     │     Pattern     │    Example      │   Traversal     │
    ├─────────────────┼─────────────────┼─────────────────┼─────────────────┤
    │Info Retrieval   │What is {kpi} of │What is revenue  │Direct lookup    │
    │                 │{value}?         │of Germany?      │                 │
    ├─────────────────┼─────────────────┼─────────────────┼─────────────────┤
    │Root Cause       │Why is {kpi}     │Why is revenue   │3-hop analysis   │
    │Analysis         │{trend} in       │decreasing in    │                 │
    │                 │{value}?         │Berlin?          │                 │
    ├─────────────────┼─────────────────┼─────────────────┼─────────────────┤
    │Anomaly Detection│Is {kpi}         │Is AOV anomalous │Anomaly score    │
    │                 │anomalous in     │in Munich?       │calculation      │
    │                 │{value}?         │                 │                 │
    ├─────────────────┼─────────────────┼─────────────────┼─────────────────┤
    │System Overview  │Show me graph    │What data is     │Graph statistics │
    │                 │statistics       │available?       │                 │
    └─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

## 🎯 Graph Statistics Visualization

### Node Distribution
```
                    📊 NODE DISTRIBUTION
                    =====================

    Geographic Nodes: ~55 nodes
    ├── Country Level: 10 nodes (2 countries × 5 KPIs)
    ├── State Level: 20 nodes (4 states × 5 KPIs)
    └── City Level: 25 nodes (5 cities × 5 KPIs)

    Product Nodes: ~30 nodes
    ├── Category Level: 10 nodes (2 categories × 5 KPIs)
    └── Product Level: 20 nodes (4 products × 5 KPIs)

    Hybrid Nodes: ~85 nodes
    ├── Country×Category: 20 nodes (4 combinations × 5 KPIs)
    ├── Country×Product: 20 nodes (4 combinations × 5 KPIs)
    ├── State×Product: 40 nodes (8 combinations × 5 KPIs)
    └── City×Product: 50 nodes (10 combinations × 5 KPIs)

    Total: ~170 nodes
```

### Edge Distribution
```
                    🔗 EDGE DISTRIBUTION
                    =====================

    Causal Edges: ~150 edges
    ├── Direct causal relationships between KPIs
    └── 5 KPIs × ~30 levels = ~150 causal connections

    Hierarchical Edges: ~180 edges
    ├── Geographic hierarchy: ~10 edges
    ├── Product hierarchy: ~4 edges
    └── Hybrid hierarchy: ~166 edges

    Total: ~378 edges
```

## 🛠️ Technical Architecture Visualization

### System Components
```
                    🏗️ SYSTEM ARCHITECTURE
                    =======================

    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
    │   Query Input   │    │  Query Processor│    │ Graph Traversal │
    │                 │    │                 │    │                 │
    │ Natural Language│───▶│ Entity Extraction│───▶│ 3-Hop Analysis  │
    │                 │    │ Classification  │    │                 │
    └─────────────────┘    └─────────────────┘    └─────────────────┘
           │                        │                        │
           ▼                        ▼                        ▼
    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
    │  Data Sources   │    │ Metadata Manager│    │ Analysis Engine │
    │                 │    │                 │    │                 │
    │ CSV Files       │    │ System Config   │    │ Anomaly Detect  │
    │ JSON Files      │    │ Relationships   │    │ Root Cause      │
    └─────────────────┘    └─────────────────┘    └─────────────────┘
           │                        │                        │
           ▼                        ▼                        ▼
    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
    │ Graph Storage   │    │ LLM Integration │    │ Output Format   │
    │                 │    │                 │    │                 │
    │ JSON Format     │    │ OpenAI GPT      │    │ Business        │
    │ JanusGraph      │    │ Narrative Gen   │    │ Insights        │
    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

*This visualization guide provides a comprehensive visual representation of the graph structure used in the Business Intelligence Anomaly Analysis System. Use these diagrams to understand the relationships and architecture of the system.*
