import pandas as pd
import numpy as np

class DataProcessor:
    @staticmethod
    def clean_data(df):
        """Clean and prepare data"""
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values
        df = df.fillna(method='forward').fillna(method='backward')
        
        # Ensure proper data types
        numeric_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    @staticmethod
    def resample_data(df, timeframe):
        """Resample data to different timeframe"""
        agg_dict = {
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }
        return df.resample(timeframe).agg(agg_dict).dropna()
    
    @staticmethod
    def calculate_returns(df):
        """Calculate various return metrics"""
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        df['cumulative_returns'] = (1 + df['returns']).cumprod()
        return df