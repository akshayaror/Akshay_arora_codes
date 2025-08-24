#!/usr/bin/env python3
"""
Data Loader
Loads real data from CSV files and calculates actual anomalies
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class DataLoader:
    """Loads and processes real data from CSV files"""
    
    def __init__(self, data_directory: str = None):
        """Initialize with data directory"""
        if data_directory is None:
            # Default to data directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_directory = os.path.join(current_dir, "..", "..", "data")
        
        self.data_directory = data_directory
        self.dataframes = {}
        self.anomaly_threshold = 50.0  # Default threshold
    
    def load_csv_data(self, filename: str) -> pd.DataFrame:
        """Load data from CSV file"""
        filepath = os.path.join(self.data_directory, filename)
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            # Convert date column to datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            return df
        else:
            raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    def load_all_data(self) -> Dict[str, pd.DataFrame]:
        """Load all CSV files in the data directory"""
        csv_files = [f for f in os.listdir(self.data_directory) if f.endswith('.csv')]
        
        for filename in csv_files:
            try:
                df = self.load_csv_data(filename)
                self.dataframes[filename] = df
                print(f"✅ Loaded {filename}: {len(df)} rows, {len(df.columns)} columns")
            except Exception as e:
                print(f"❌ Error loading {filename}: {e}")
        
        return self.dataframes
    
    def get_kpi_values(self, level: str, value: str, kpi: str) -> List[float]:
        """Get KPI values for a specific level, value, and KPI"""
        # Find the appropriate CSV file based on level
        filename = f"{level}.csv"
        
        if filename not in self.dataframes:
            print(f"❌ Data not loaded for {filename}")
            return []
        
        df = self.dataframes[filename]
        
        # Map level to column name
        level_column_map = {
            "country_level": "country",
            "state_level": "state", 
            "city_level": "city",
            "category_level": "category",
            "product_level": "product_name"
        }
        
        column_name = level_column_map.get(level)
        if not column_name or column_name not in df.columns:
            print(f"❌ Column {column_name} not found in {filename}")
            return []
        
        # Filter data for the specific value
        filtered_df = df[df[column_name] == value]
        
        if filtered_df.empty:
            print(f"❌ No data found for {value} in {level}")
            return []
        
        # Get KPI values sorted by date
        if kpi not in filtered_df.columns:
            print(f"❌ KPI {kpi} not found in {filename}")
            return []
        
        values = filtered_df.sort_values('date')[kpi].tolist()
        return values
    
    def calculate_anomaly_stats(self, values: List[float]) -> Dict:
        """Calculate anomaly statistics for a list of values"""
        if not values:
            return {
                "mean": 0.0,
                "max": 0.0,
                "min": 0.0,
                "std": 0.0,
                "anomaly_percentage": 0.0,
                "is_anomalous": False
            }
        
        values_array = np.array(values)
        mean = np.mean(values_array)
        max_val = np.max(values_array)
        min_val = np.min(values_array)
        std = np.std(values_array)
        
        # Calculate anomaly percentage based on recent trend
        if len(values) >= 3:
            # Compare recent values to historical average
            recent_values = values[-3:]  # Last 3 values
            historical_avg = np.mean(values[:-3]) if len(values) > 3 else mean
            
            if historical_avg > 0:
                # Calculate percentage change
                recent_avg = np.mean(recent_values)
                percentage_change = abs((recent_avg - historical_avg) / historical_avg) * 100
            else:
                percentage_change = 0.0
        else:
            percentage_change = 0.0
        
        # Determine if anomalous based on threshold
        is_anomalous = percentage_change > self.anomaly_threshold
        
        return {
            "mean": float(mean),
            "max": float(max_val),
            "min": float(min_val),
            "std": float(std),
            "anomaly_percentage": float(percentage_change),
            "is_anomalous": is_anomalous
        }
    
    def get_time_periods(self) -> List[str]:
        """Get all time periods from the data"""
        all_dates = set()
        
        for df in self.dataframes.values():
            if 'date' in df.columns:
                dates = df['date'].dt.strftime('%Y-%m-%d').unique()
                all_dates.update(dates)
        
        return sorted(list(all_dates))
    
    def get_dimension_values(self, level: str) -> List[str]:
        """Get all values for a specific dimension level"""
        filename = f"{level}.csv"
        
        if filename not in self.dataframes:
            return []
        
        df = self.dataframes[filename]
        
        # Map level to column name
        level_column_map = {
            "country_level": "country",
            "state_level": "state", 
            "city_level": "city",
            "category_level": "category",
            "product_level": "product_name"
        }
        
        column_name = level_column_map.get(level)
        if not column_name or column_name not in df.columns:
            return []
        
        return df[column_name].unique().tolist()
    
    def get_available_kpis(self) -> List[str]:
        """Get all available KPIs from the data"""
        all_kpis = set()
        
        for df in self.dataframes.values():
            # Exclude non-KPI columns
            exclude_columns = ['date', 'country', 'state', 'city', 'category', 'product_name']
            kpi_columns = [col for col in df.columns if col not in exclude_columns]
            all_kpis.update(kpi_columns)
        
        return sorted(list(all_kpis))
    
    def validate_data_consistency(self) -> bool:
        """Validate that data is consistent across files"""
        try:
            # Check that all files have the same date range
            date_ranges = {}
            for filename, df in self.dataframes.items():
                if 'date' in df.columns:
                    min_date = df['date'].min()
                    max_date = df['date'].max()
                    date_ranges[filename] = (min_date, max_date)
            
            # Check for consistency
            if len(set(date_ranges.values())) > 1:
                print("⚠️ Warning: Date ranges are not consistent across files")
                for filename, (min_date, max_date) in date_ranges.items():
                    print(f"   {filename}: {min_date} to {max_date}")
            
            # Check that KPIs are consistent
            kpi_sets = {}
            for filename, df in self.dataframes.items():
                exclude_columns = ['date', 'country', 'state', 'city', 'category', 'product_name']
                kpis = [col for col in df.columns if col not in exclude_columns]
                kpi_sets[filename] = set(kpis)
            
            if len(set(map(tuple, kpi_sets.values()))) > 1:
                print("⚠️ Warning: KPI sets are not consistent across files")
                for filename, kpis in kpi_sets.items():
                    print(f"   {filename}: {sorted(kpis)}")
            
            print("✅ Data consistency validation completed")
            return True
            
        except Exception as e:
            print(f"❌ Data consistency validation failed: {e}")
            return False
