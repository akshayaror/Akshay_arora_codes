# 🎯 User Inputs Guide: Generalized Anomaly Analysis System

## 📋 **What Users Need to Provide**

The system is completely generalized and can work with **any domain** by simply providing the right configuration. Here's what users need to provide:

---

## 🏗️ **1. Metadata Configuration (JSON File)**

### **Required Structure:**
```json
{
  "dimension_sets": [...],
  "hybrid_hierarchies": [...],
  "kpis": [...],
  "causal_relationships": [...],
  "time_periods": [...],
  "max_traversal_depth": 3
}
```

### **A. Dimension Sets**
Define your hierarchical dimensions (e.g., Country → State → City)

```json
{
  "name": "Set1",
  "dimensions": ["country_level", "state_level", "city_level"],
  "values": {
    "country_level": ["France", "Germany"],
    "state_level": ["Bavaria", "Berlin"],
    "city_level": ["Munich", "Paris"]
  }
}
```

### **B. KPIs (Key Performance Indicators)**
Define what metrics you want to track:

```json
{
  "name": "revenue",
  "display_name": "Total Revenue",
  "unit": "currency",
  "direction": "higher_better",
  "base_value": 10000.0
}
```

### **C. Causal Relationships**
Define how KPIs affect each other:

```json
{
  "cause_kpi": "orders",
  "effect_kpi": "revenue",
  "relationship_type": "direct",
  "strength": 0.9
}
```

### **D. Hybrid Hierarchies (Optional)**
Combine dimensions from different sets:

```json
{
  "name": "Country*Product",
  "dimensions": ["country_level", "product_level"],
  "values": ["Germany*iPhone", "France*Galaxy"]
}
```

---

## 📊 **2. Data Files (CSV Format)**

### **Required Structure:**
Each CSV file should contain:
- **Date column**: `date`
- **Dimension columns**: e.g., `country`, `state`, `city`
- **KPI columns**: e.g., `revenue`, `orders`, `customers`
- **Anomaly columns**: `{kpi_name}_anomaly` (0 or 1)

### **Example CSV Structure:**
```csv
date,country,revenue,orders,revenue_anomaly,orders_anomaly
2024-01-01,Germany,45000,120,0,0
2024-01-08,Germany,42000,110,1,1
2024-01-15,Germany,38000,95,1,1
```

---

## 🎯 **3. Use Case Examples**

### **Example 1: E-commerce**
```json
{
  "dimension_sets": [
    {
      "name": "Geography",
      "dimensions": ["country", "state", "city"]
    },
    {
      "name": "Product",
      "dimensions": ["category", "product"]
    }
  ],
  "kpis": ["revenue", "orders", "customers", "aov"],
  "causal_relationships": [
    {"cause": "customers", "effect": "orders"},
    {"cause": "orders", "effect": "revenue"}
  ]
}
```

### **Example 2: Manufacturing**
```json
{
  "dimension_sets": [
    {
      "name": "Production",
      "dimensions": ["plant", "line", "shift"]
    }
  ],
  "kpis": ["production_volume", "quality_score", "downtime"],
  "causal_relationships": [
    {"cause": "downtime", "effect": "production_volume", "type": "inverse"}
  ]
}
```

### **Example 3: Healthcare**
```json
{
  "dimension_sets": [
    {
      "name": "Facility",
      "dimensions": ["hospital", "department", "ward"]
    }
  ],
  "kpis": ["patient_satisfaction", "wait_time", "treatment_success"],
  "causal_relationships": [
    {"cause": "wait_time", "effect": "patient_satisfaction", "type": "inverse"}
  ]
}
```

---

## 🚀 **4. How to Use with New Data**

### **Step 1: Create Metadata File**
```bash
# Create your metadata file
cp data/system_metadata.json data/my_use_case_metadata.json
# Edit the file with your specific configuration
```

### **Step 2: Prepare Data Files**
```bash
# Create CSV files for each dimension level
# Example: country_level.csv, state_level.csv, city_level.csv
```

### **Step 3: Run the System**
```bash
# Update the metadata path in your query
python run_generalized_query.py "What is the revenue of Germany on 2024-01-15?"
```

---

## 📝 **5. Minimal Required Inputs**

### **For Basic Use:**
1. **1 Metadata JSON file** with:
   - At least 1 dimension set
   - At least 2 KPIs
   - At least 1 causal relationship
   - Time periods

2. **1 CSV file** with:
   - Date column
   - Dimension columns
   - KPI columns
   - Anomaly columns

### **For Advanced Use:**
1. **Multiple dimension sets**
2. **Hybrid hierarchies**
3. **Multiple CSV files** (one per dimension level)
4. **Complex causal relationships**

---

## 🔧 **6. Configuration Examples**

### **Simple Retail Store:**
```json
{
  "dimension_sets": [
    {
      "name": "Store",
      "dimensions": ["region", "store"],
      "values": {
        "region": ["North", "South"],
        "store": ["Store A", "Store B"]
      }
    }
  ],
  "kpis": [
    {"name": "sales", "direction": "higher_better"},
    {"name": "customers", "direction": "higher_better"}
  ],
  "causal_relationships": [
    {"cause_kpi": "customers", "effect_kpi": "sales"}
  ]
}
```

### **Complex Manufacturing:**
```json
{
  "dimension_sets": [
    {
      "name": "Production",
      "dimensions": ["plant", "line", "product"],
      "values": {
        "plant": ["Plant A", "Plant B"],
        "line": ["Line 1", "Line 2"],
        "product": ["Product X", "Product Y"]
      }
    }
  ],
  "hybrid_hierarchies": [
    {
      "name": "Plant*Product",
      "values": ["Plant A*Product X", "Plant B*Product Y"]
    }
  ],
  "kpis": [
    {"name": "output", "direction": "higher_better"},
    {"name": "quality", "direction": "higher_better"},
    {"name": "downtime", "direction": "lower_better"}
  ],
  "causal_relationships": [
    {"cause_kpi": "downtime", "effect_kpi": "output", "type": "inverse"},
    {"cause_kpi": "quality", "effect_kpi": "output"}
  ]
}
```

---

## ✅ **7. Validation Checklist**

Before running the system, ensure:

- [ ] **Metadata JSON** is valid JSON format
- [ ] **CSV files** have required columns (date, dimensions, KPIs, anomalies)
- [ ] **Dimension values** in metadata match CSV data
- [ ] **KPI names** in metadata match CSV column names
- [ ] **Causal relationships** reference valid KPI names
- [ ] **Time periods** in metadata match CSV dates
- [ ] **Anomaly columns** exist for each KPI (`{kpi_name}_anomaly`)

---

## 🎯 **8. Quick Start Template**

### **Minimal Working Example:**
1. **metadata.json**:
```json
{
  "dimension_sets": [
    {
      "name": "Set1",
      "dimensions": ["level"],
      "values": {"level": ["A", "B"]}
    }
  ],
  "kpis": [
    {"name": "metric1", "direction": "higher_better"},
    {"name": "metric2", "direction": "higher_better"}
  ],
  "causal_relationships": [
    {"cause_kpi": "metric1", "effect_kpi": "metric2"}
  ],
  "time_periods": ["2024-01-01", "2024-01-02"]
}
```

2. **data.csv**:
```csv
date,level,metric1,metric2,metric1_anomaly,metric2_anomaly
2024-01-01,A,100,200,0,0
2024-01-02,A,90,180,1,1
```

3. **Run**:
```bash
python run_generalized_query.py "What is metric1 of A on 2024-01-02?"
```

---

## 🚀 **9. Advanced Features**

### **Predictive Analysis:**
- Extend time periods to future dates
- Set anomaly flags to 1 for future dates
- System will use future tense in narratives

### **Multi-hop Traversal:**
- Set `max_traversal_depth` in metadata
- System will traverse up to N levels deep
- Useful for complex root cause analysis

### **Hybrid Hierarchies:**
- Combine dimensions from different sets
- Enable cross-dimensional analysis
- Example: Country*Product, Region*Category

---

## 💡 **10. Best Practices**

1. **Start Simple**: Begin with 2-3 KPIs and 1-2 dimensions
2. **Validate Data**: Ensure CSV data matches metadata exactly
3. **Test Incrementally**: Add complexity gradually
4. **Use Meaningful Names**: Clear KPI and dimension names
5. **Document Relationships**: Well-defined causal relationships
6. **Regular Updates**: Keep data and metadata in sync

---

## 🆘 **11. Common Issues & Solutions**

### **Issue**: "Node not found"
**Solution**: Check that dimension values in metadata match CSV data exactly

### **Issue**: "No data found"
**Solution**: Ensure CSV files are in the correct location and format

### **Issue**: "Invalid KPI name"
**Solution**: Verify KPI names in causal relationships exist in metadata

### **Issue**: "Date not found"
**Solution**: Check that dates in queries match time_periods in metadata

---

This system is designed to be **completely domain-agnostic** and can work with any business use case by simply providing the right configuration! 🎯
