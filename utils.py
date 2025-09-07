
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
import ta

def format_currency(amount):
    '''Format amount as Indian currency'''
    return f"₹{amount:,.2f}"

def format_percentage(value):
    '''Format value as percentage'''
    return f"{value:.2f}%"

def calculate_portfolio_metrics(returns):
    '''Calculate comprehensive portfolio metrics'''
    if len(returns) == 0:
        return {}
    
    # Convert to numpy array
    returns = np.array(returns)
    
    # Basic metrics
    total_return = (returns + 1).prod() - 1
    annualized_return = (returns + 1).prod() ** (252 / len(returns)) - 1
    volatility = returns.std() * np.sqrt(252)
    sharpe_ratio = annualized_return / volatility if volatility != 0 else 0
    
    # Drawdown metrics
    cumulative = (returns + 1).cumprod()
    running_max = np.maximum.accumulate(cumulative)
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()
    
    # Win/Loss metrics
    winning_periods = len(returns[returns > 0])
    losing_periods = len(returns[returns < 0])
    win_rate = winning_periods / len(returns) if len(returns) > 0 else 0
    
    # Average win/loss
    avg_win = returns[returns > 0].mean() if len(returns[returns > 0]) > 0 else 0
    avg_loss = returns[returns < 0].mean() if len(returns[returns < 0]) > 0 else 0
    profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0
    
    return {
        'total_return': total_return,
        'annualized_return': annualized_return,
        'volatility': volatility,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'win_rate': win_rate,
        'winning_periods': winning_periods,
        'losing_periods': losing_periods,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'profit_factor': profit_factor
    }

def validate_data(df):
    '''Validate OHLCV data'''
    required_columns = ['open', 'high', 'low', 'close', 'volume']
    
    # Check if required columns exist
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        return False, f"Missing columns: {missing_columns}"
    
    # Check for negative prices
    price_columns = ['open', 'high', 'low', 'close']
    for col in price_columns:
        if (df[col] <= 0).any():
            return False, f"Invalid {col} prices found (negative or zero)"
    
    # Check high >= low
    if (df['high'] < df['low']).any():
        return False, "High prices cannot be less than low prices"
    
    # Check if close is within high-low range
    if ((df['close'] > df['high']) | (df['close'] < df['low'])).any():
        return False, "Close prices must be within high-low range"
    
    return True, "Data validation passed"

@st.cache_data
def load_sample_data():
    '''Load sample data for testing'''
    dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='D')
    np.random.seed(42)
    
    # Generate realistic price data
    initial_price = 1000
    returns = np.random.normal(0.001, 0.02, len(dates))
    prices = [initial_price]
    
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    # Create OHLCV data
    data = []
    for i, (date, price) in enumerate(zip(dates, prices)):
        daily_vol = abs(np.random.normal(0, 0.015))
        high = price * (1 + daily_vol)
        low = price * (1 - daily_vol)
        open_price = prices[i-1] if i > 0 else price
        volume = np.random.randint(100000, 1000000)
        
        data.append({
            'open': open_price,
            'high': high,
            'low': low,
            'close': price,
            'volume': volume
        })
    
    df = pd.DataFrame(data, index=dates)
    return df

def export_data(df, filename):
    '''Export data to CSV'''
    try:
        df.to_csv(filename)
        return True, f"Data exported to {filename}"
    except Exception as e:
        return False, f"Error exporting data: {str(e)}"

def import_data(file):
    '''Import data from uploaded file'''
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file, index_col=0, parse_dates=True)
        elif file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file, index_col=0, parse_dates=True)
        else:
            return None, "Unsupported file format"
        
        # Validate the imported data
        is_valid, message = validate_data(df)
        if not is_valid:
            return None, message
        
        return df, "Data imported successfully"
    except Exception as e:
        return None, f"Error importing data: {str(e)}"
    
def moving_average(data, window):
    """Calculate simple moving average"""
    return data.rolling(window=window).mean()

def exponential_moving_average(data, window):
    """Calculate exponential moving average"""
    return data.ewm(span=window).mean()

def rsi(data, period=14):
    """Calculate RSI using ta library"""
    return ta.momentum.RSIIndicator(data, window=period).rsi()

def macd(data, fast=12, slow=26, signal=9):
    """Calculate MACD using ta library"""
    macd_indicator = ta.trend.MACD(data, window_fast=fast, window_slow=slow, window_sign=signal)
    return {
        'macd': macd_indicator.macd(),
        'macd_signal': macd_indicator.macd_signal(),
        'macd_histogram': macd_indicator.macd_diff()
    }

def bollinger_bands(data, window=20, std=2):
    """Calculate Bollinger Bands using ta library"""
    bb = ta.volatility.BollingerBands(data, window=window, window_dev=std)
    return {
        'bb_upper': bb.bollinger_hband(),
        'bb_middle': bb.bollinger_mavg(),
        'bb_lower': bb.bollinger_lband()
    }

def add_all_indicators(df, ma_short=20, ma_long=50, rsi_period=14,
                        macd_fast=12, macd_slow=26, macd_signal=9, 
                        bb_period=20, bb_std=2):
    """Add all technical indicators to dataframe"""
    result = df.copy()
    
    # Moving averages
    result[f'ma_{ma_short}'] = moving_average(df['close'], ma_short)
    result[f'ma_{ma_long}'] = moving_average(df['close'], ma_long)
    result[f'ema_{ma_short}'] = exponential_moving_average(df['close'], ma_short)
    
    # RSI
    result['rsi'] = rsi(df['close'], rsi_period)
    
    # MACD
    macd_data = macd(df['close'], macd_fast, macd_slow, macd_signal)
    result['macd'] = macd_data['macd']
    result['macd_signal'] = macd_data['macd_signal']
    result['macd_histogram'] = macd_data['macd_histogram']
    
    # Bollinger Bands
    bb_data = bollinger_bands(df['close'], bb_period, bb_std)
    result['bb_upper'] = bb_data['bb_upper']
    result['bb_middle'] = bb_data['bb_middle']
    result['bb_lower'] = bb_data['bb_lower']
    
    return result