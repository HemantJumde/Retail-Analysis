# src/data_processing.py
"""Data cleaning and preprocessing utilities"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataProcessor:
    """Handle data cleaning and feature engineering"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.original_shape = df.shape
        
    def check_data_quality(self):
        """Generate data quality report"""
        report = {
            'Total Rows': len(self.df),
            'Total Columns': len(self.df.columns),
            'Duplicate Rows': self.df.duplicated().sum(),
            'Missing Values': self.df.isnull().sum().sum(),
            'Data Types': self.df.dtypes.to_dict()
        }
        return report
    
    def handle_missing_values(self, strategy='mean'):
        """Handle missing values"""
        # For numerical columns
        numerical_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if self.df[col].isnull().sum() > 0:
                if strategy == 'mean':
                    self.df[col].fillna(self.df[col].mean(), inplace=True)
                elif strategy == 'median':
                    self.df[col].fillna(self.df[col].median(), inplace=True)
                elif strategy == 'drop':
                    self.df.dropna(subset=[col], inplace=True)
        
        # For categorical columns
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if self.df[col].isnull().sum() > 0:
                self.df[col].fillna(self.df[col].mode()[0], inplace=True)
        
        return self
    
    def remove_duplicates(self):
        """Remove duplicate rows"""
        self.df.drop_duplicates(inplace=True)
        return self
    
    def handle_outliers(self, columns=None, method='iqr', threshold=1.5):
        """Remove or cap outliers"""
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns
        
        for col in columns:
            if method == 'iqr':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - threshold * IQR
                upper = Q3 + threshold * IQR
                
                # Cap outliers instead of removing
                self.df[col] = np.where(self.df[col] < lower, lower,
                                       np.where(self.df[col] > upper, upper, self.df[col]))
        
        return self
    
    def convert_data_types(self, conversions=None):
        """Convert column data types"""
        if conversions is None:
            # Auto-detect date columns
            date_cols = self.df.select_dtypes(include=['object']).columns
            for col in date_cols:
                if 'date' in col.lower() or 'time' in col.lower():
                    try:
                        self.df[col] = pd.to_datetime(self.df[col])
                    except:
                        pass
        else:
            for col, dtype in conversions.items():
                self.df[col] = self.df[col].astype(dtype)
        
        return self
    
    def create_features(self, date_col='order_date'):
        """Engineer features from existing columns"""
        
        # Date-based features
        if date_col in self.df.columns:
            self.df[date_col] = pd.to_datetime(self.df[date_col])
            self.df['Year'] = self.df[date_col].dt.year
            self.df['Month'] = self.df[date_col].dt.month
            self.df['DayOfWeek'] = self.df[date_col].dt.dayofweek
            self.df['Quarter'] = self.df[date_col].dt.quarter
            self.df['IsWeekend'] = self.df['DayOfWeek'].isin([5, 6]).astype(int)
        
        # Numerical features
        numerical_cols = self.df.select_dtypes(include=[np.number]).columns
        
        # Log transformation for skewed distributions
        for col in numerical_cols:
            if (self.df[col] > 0).all():
                skewness = self.df[col].skew()
                if abs(skewness) > 1:
                    self.df[f'{col}_log'] = np.log1p(self.df[col])
        
        return self
    
    def normalize_scale(self, columns=None, method='minmax'):
        """Normalize/Scale features"""
        from sklearn.preprocessing import MinMaxScaler, StandardScaler
        
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns
        
        if method == 'minmax':
            scaler = MinMaxScaler()
        else:  # standard
            scaler = StandardScaler()
        
        self.df[columns] = scaler.fit_transform(self.df[columns])
        return self
    
    def get_processed_data(self):
        """Return processed dataframe"""
        print(f"Original shape: {self.original_shape}")
        print(f"Processed shape: {self.df.shape}")
        print(f"Rows removed: {self.original_shape[0] - self.df.shape[0]}")
        return self.df


# Example usage
if __name__ == "__main__":
    # Load data
    df = pd.read_csv('data/raw/ecommerce_data.csv')
    
    # Process data
    processor = DataProcessor(df)
    processor.check_data_quality()
    
    processed_df = (processor
                    .handle_missing_values('mean')
                    .remove_duplicates()
                    .handle_outliers()
                    .convert_data_types()
                    .create_features()
                    .get_processed_data())
    
    # Save processed data
    processed_df.to_csv('data/processed/ecommerce_data_cleaned.csv', index=False)
