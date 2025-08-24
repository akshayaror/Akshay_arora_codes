#!/usr/bin/env python3
"""
Simple Data Loader
Loads data from CSV files without external dependencies
Now supports reading anomaly columns from data (kpi_name_anomaly format)
"""

import os
import csv
from typing import Dict, List, Set, Optional

class SimpleDataLoader:
    def __init__(self, data_folder: str = "data", anomaly_threshold: float = 50.0):
        self.data_folder = data_folder
        self.anomaly_threshold = anomaly_threshold
        self.data = {}
        self.dimension_values = {}
        self.time_periods = set()
        self.kpi_names = set()
        self.anomaly_columns = set()
        
    def load_all_data(self):
        """Load all CSV files from data folder"""
        print("📊 Loading data from CSV files...")
        
        for file in os.listdir(self.data_folder):
            if file.endswith('.csv') and not file.startswith('~'):
                self.load_csv_file(file)
                
        print(f"✅ Loaded {len(self.data)} CSV files")
        
    def load_csv_file(self, filename: str):
        """Load a single CSV file"""
        file_path = os.path.join(self.data_folder, filename)
        
        try:
            with open(file_path, 'r') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                
            if rows:
                self.data[filename] = rows
                print(f"✅ Loaded {filename}: {len(rows)} rows")
                
                # Extract column information
                columns = list(rows[0].keys())
                self._extract_column_info(filename, columns, rows)
                
        except Exception as e:
            print(f"❌ Error loading {filename}: {e}")
            
    def _extract_column_info(self, filename: str, columns: List[str], rows: List[Dict]):
        """Extract KPI names, anomaly columns, and dimension values"""
        
        # Extract KPI names (numeric columns that are not anomaly columns or dimension columns)
        for col in columns:
            # Skip date/time columns
            if col in ['date', 'time']:
                continue
                
            # Skip dimension columns (country, state, city, category, product, etc.)
            if any(dim in col.lower() for dim in ['country', 'state', 'city', 'category', 'product', 'region', 'store', 'department']):
                continue
                
            # Skip anomaly columns
            if col.endswith('_anomaly'):
                self.anomaly_columns.add(col)
                continue
                
            # Add as KPI
            self.kpi_names.add(col)
        
        # Extract time periods
        for row in rows:
            if 'date' in row and row['date']:
                self.time_periods.add(row['date'])
            elif 'time' in row and row['time']:
                self.time_periods.add(row['time'])
        
        # Extract dimension values (columns containing 'level' or dimension names)
        for col in columns:
            if any(dim in col.lower() for dim in ['country', 'state', 'city', 'category', 'product', 'region', 'store', 'department']):
                dimension_name = col + '_level' if not col.endswith('_level') else col
                if dimension_name not in self.dimension_values:
                    self.dimension_values[dimension_name] = set()
                
                for row in rows:
                    if row.get(col):
                        self.dimension_values[dimension_name].add(row[col])
    
    def get_dimension_values(self, dimension: str) -> List[str]:
        """Get unique values for a dimension"""
        values = self.dimension_values.get(dimension, set())
        return sorted(list(values))
    
    def get_time_periods(self) -> List[str]:
        """Get all time periods"""
        return sorted(list(self.time_periods))
    
    def get_available_kpis(self) -> List[str]:
        """Get all available KPI names"""
        return sorted(list(self.kpi_names))
    
    def get_kpi_data(self, kpi: str, level: str, value: str) -> Optional[Dict]:
        """Get KPI data for a specific dimension level and value"""
        kpi_values = []
        anomaly_values = []
        time_periods = []
        
        # Find the CSV file that contains this level
        target_file = None
        
        # First, try to find files with level/value format (hybrid hierarchies)
        for filename, rows in self.data.items():
            if rows and 'level' in rows[0]:
                file_level = rows[0]['level']
                if file_level == level:
                    target_file = filename
                    break
        
        if not target_file:
            # For hybrid hierarchies, try to find the corresponding CSV file
            if '*' in level:
                # Try alternative mapping for hybrid hierarchies
                # State*Product -> state_product_level.csv
                # Country*Category -> country_category_level.csv
                # Country*Product -> country_product_level.csv
                # City*Product -> city_product_level.csv
                level_mapping = {
                    'State*Product': 'state_product_level.csv',
                    'Country*Category': 'country_category_level.csv',
                    'Country*Product': 'country_product_level.csv',
                    'City*Product': 'city_product_level.csv'
                }
                if level in level_mapping and level_mapping[level] in self.data:
                    target_file = level_mapping[level]
        
        if not target_file:
            # Try to find regular dimension files (without level column)
            # Extract dimension name from level (e.g., "country_level" -> "country")
            if level.endswith('_level'):
                dimension_name = level.replace('_level', '')
                # Look for files that contain this dimension name
                for filename in self.data.keys():
                    # Exact match for standard level files (e.g., country_level.csv)
                    if filename == f"{dimension_name}_level.csv":
                        target_file = filename
                        break
        
        if not target_file:
            return None
        
        # Extract data for this specific value
        rows = self.data[target_file]
        
        # Check if this file has level/value format or direct dimension format
        if 'level' in rows[0] and 'value' in rows[0]:
            # Hybrid hierarchy format
            for row in rows:
                # For hybrid hierarchies, check if the value matches
                if row.get('value') == value:
                    # Get KPI value
                    if kpi in row:
                        try:
                            kpi_value = float(row[kpi])
                            kpi_values.append(kpi_value)
                        except (ValueError, TypeError):
                            kpi_values.append(0.0)
                    
                    # Get anomaly value
                    anomaly_col = f"{kpi}_anomaly"
                    if anomaly_col in row:
                        try:
                            anomaly_value = int(row[anomaly_col])
                            anomaly_values.append(anomaly_value)
                        except (ValueError, TypeError):
                            anomaly_values.append(0)
                    
                    # Get time period
                    if 'date' in row:
                        time_periods.append(row['date'])
        else:
            # Regular dimension format (e.g., country_level.csv has 'country' column)
            # Extract dimension name from filename
            dimension_name = target_file.replace('_level.csv', '').replace('.csv', '')
            
            for row in rows:
                if row.get(dimension_name) == value:
                    # Get KPI value
                    if kpi in row:
                        try:
                            kpi_value = float(row[kpi])
                            kpi_values.append(kpi_value)
                        except (ValueError, TypeError):
                            kpi_values.append(0.0)
                    
                    # Get anomaly value
                    anomaly_col = f"{kpi}_anomaly"
                    if anomaly_col in row:
                        try:
                            anomaly_value = int(row[anomaly_col])
                            anomaly_values.append(anomaly_value)
                        except (ValueError, TypeError):
                            anomaly_values.append(0)
                    
                    # Get time period
                    if 'date' in row:
                        time_periods.append(row['date'])
        
        if not kpi_values:
            return None
        
        return {
            'kpi_values': kpi_values,
            'anomaly_values': anomaly_values,
            'time_periods': time_periods
        }
    
    def get_current_date(self, level: str, value: str) -> str:
        """Get the most recent date for a specific dimension"""
        data = self.get_kpi_data('total_revenue', level, value)
        if data and data['time_periods']:
            return data['time_periods'][-1]
        return "Unknown"
    
    def get_available_anomaly_columns(self) -> List[str]:
        """Get all available anomaly column names"""
        return sorted(list(self.anomaly_columns))
    
    def get_kpi_values(self, level: str, value: str, kpi: str) -> List[float]:
        """Get KPI values for a specific dimension level and value"""
        values = []
        
        for filename, rows in self.data.items():
            for row in rows:
                # Check if this row matches the dimension level and value
                if self._matches_dimension(row, level, value):
                    # Get the KPI value
                    kpi_value = row.get(kpi)
                    if kpi_value:
                        try:
                            values.append(float(kpi_value))
                        except (ValueError, TypeError):
                            continue
        
        return values
    
    def get_anomaly_values(self, level: str, value: str, kpi: str) -> List[int]:
        """Get anomaly values for a specific dimension level, value, and KPI"""
        anomaly_column = f"{kpi}_anomaly"
        anomaly_values = []
        
        for filename, rows in self.data.items():
            for row in rows:
                # Check if this row matches the dimension level and value
                if self._matches_dimension(row, level, value):
                    # Get the anomaly value
                    anomaly_value = row.get(anomaly_column)
                    if anomaly_value is not None:
                        try:
                            # Convert to int (0 or 1)
                            anomaly_values.append(int(anomaly_value))
                        except (ValueError, TypeError):
                            # Default to 0 if invalid
                            anomaly_values.append(0)
                    else:
                        # Default to 0 if column doesn't exist
                        anomaly_values.append(0)
        
        return anomaly_values
    
    def get_current_kpi_value(self, level: str, value: str, kpi: str) -> float:
        """Get the KPI value for the current date"""
        current_date = self.get_current_date(level, value)
        if not current_date:
            return 0.0
        
        for filename, rows in self.data.items():
            for row in rows:
                if (row.get('date') == current_date and 
                    self._matches_dimension(row, level, value)):
                    kpi_value = row.get(kpi)
                    if kpi_value:
                        try:
                            return float(kpi_value)
                        except (ValueError, TypeError):
                            return 0.0
        
        return 0.0
    
    def get_current_anomaly_status(self, level: str, value: str, kpi: str) -> bool:
        """Get the anomaly status for the current date"""
        current_date = self.get_current_date(level, value)
        if not current_date:
            return False
        
        anomaly_column = f"{kpi}_anomaly"
        
        for filename, rows in self.data.items():
            for row in rows:
                if (row.get('date') == current_date and 
                    self._matches_dimension(row, level, value)):
                    anomaly_value = row.get(anomaly_column)
                    if anomaly_value is not None:
                        try:
                            return int(anomaly_value) == 1
                        except (ValueError, TypeError):
                            return False
        
        return False
    
    def get_historical_average(self, level: str, value: str, kpi: str, periods: int = 5) -> float:
        """Get historical average for the last N periods (excluding current)"""
        current_date = self.get_current_date(level, value)
        if not current_date:
            return 0.0
        
        # Get all values for this KPI
        all_values = []
        all_dates = []
        
        for filename, rows in self.data.items():
            for row in rows:
                if self._matches_dimension(row, level, value):
                    date = row.get('date')
                    kpi_value = row.get(kpi)
                    if date and kpi_value:
                        try:
                            all_values.append(float(kpi_value))
                            all_dates.append(date)
                        except (ValueError, TypeError):
                            continue
        
        # Sort by date and get historical values (excluding current)
        if len(all_values) > 1:
            # Sort by date
            sorted_data = sorted(zip(all_dates, all_values))
            # Get historical values (excluding current date)
            historical_values = [val for date, val in sorted_data if date != current_date]
            # Get last N periods
            if len(historical_values) >= periods:
                historical_values = historical_values[-periods:]
            
            if historical_values:
                return sum(historical_values) / len(historical_values)
        
        return 0.0
    
    def calculate_current_anomaly_percentage(self, level: str, value: str, kpi: str) -> float:
        """Calculate percentage change from historical average to current value"""
        current_value = self.get_current_kpi_value(level, value, kpi)
        historical_avg = self.get_historical_average(level, value, kpi)
        
        if historical_avg > 0:
            return abs((current_value - historical_avg) / historical_avg) * 100
        return 0.0
    
    def _matches_dimension(self, row: Dict, level: str, value: str) -> bool:
        """Check if a row matches the given dimension level and value"""
        # Map level names to column names
        level_to_column = {
            'country_level': 'country',
            'state_level': 'state', 
            'city_level': 'city',
            'category_level': 'category',
            'product_level': 'product',
            'region_level': 'region',
            'store_level': 'store',
            'department_level': 'department'
        }
        
        column_name = level_to_column.get(level, level.replace('_level', ''))
        return row.get(column_name) == value
    
    def calculate_anomaly_stats(self, values: List[float], anomaly_values: List[int] = None) -> Dict:
        """Calculate anomaly statistics using provided anomaly values"""
        if not values:
            return {
                "mean": 0.0, "max": 0.0, "min": 0.0, "std": 0.0,
                "anomaly_percentage": 0.0, "is_anomalous": False
            }
        
        mean = sum(values) / len(values)
        max_val = max(values)
        min_val = min(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        std = variance ** 0.5
        
        # Use provided anomaly values if available, otherwise calculate based on threshold
        if anomaly_values and len(anomaly_values) == len(values):
            # Count anomalies from data
            anomaly_count = sum(anomaly_values)
            total_count = len(anomaly_values)
            anomaly_percentage = (anomaly_count / total_count) * 100 if total_count > 0 else 0.0
            is_anomalous = anomaly_count > 0  # Anomalous if any anomaly value is 1
        else:
            # Fallback to threshold-based calculation
            if len(values) >= 3:
                recent_values = values[-3:]
                historical_avg = sum(values[:-3]) / len(values[:-3]) if len(values) > 3 else mean
                if historical_avg > 0:
                    recent_avg = sum(recent_values) / len(recent_values)
                    anomaly_percentage = abs((recent_avg - historical_avg) / historical_avg) * 100
                else:
                    anomaly_percentage = 0.0
            else:
                anomaly_percentage = 0.0
            
            is_anomalous = anomaly_percentage > self.anomaly_threshold
        
        return {
            "mean": float(mean), "max": float(max_val), "min": float(min_val),
            "std": float(std), "anomaly_percentage": float(anomaly_percentage),
            "is_anomalous": bool(is_anomalous)
        }
    
    def validate_data_consistency(self) -> bool:
        """Validate data consistency across files"""
        print("🔍 Validating data consistency...")
        
        try:
            # Check if all files have consistent column structure
            column_sets = {}
            for filename, rows in self.data.items():
                if rows:
                    column_sets[filename] = set(rows[0].keys())
            
            # Check for common columns across files
            common_columns = set.intersection(*column_sets.values()) if column_sets else set()
            
            if not common_columns:
                print("⚠️  Warning: No common columns found across CSV files")
            
            # Check for required columns
            required_columns = ['date']
            missing_required = []
            for filename, columns in column_sets.items():
                for required in required_columns:
                    if required not in columns:
                        missing_required.append(f"{filename}:{required}")
            
            if missing_required:
                print(f"⚠️  Warning: Missing required columns: {missing_required}")
            
            print("✅ Data consistency validation completed")
            return True
            
        except Exception as e:
            print(f"❌ Data consistency validation failed: {e}")
            return False
