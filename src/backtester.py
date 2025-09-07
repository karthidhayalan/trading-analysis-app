import pandas as pd
import numpy as np

class BacktestEngine:
    def __init__(self, data):
        self.data = data.copy()
        self.results = None
    
    def ma_crossover_strategy(self, fast_period, slow_period, initial_capital, position_size):
        """Moving Average Crossover Strategy"""
        df = self.data.copy()
        
        # Calculate moving averages
        df['ma_fast'] = df['close'].rolling(window=fast_period).mean()
        df['ma_slow'] = df['close'].rolling(window=slow_period).mean()
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['ma_fast'] > df['ma_slow'], 'signal'] = 1  # Buy signal
        df.loc[df['ma_fast'] < df['ma_slow'], 'signal'] = -1  # Sell signal
        
        # Calculate positions
        df['position'] = df['signal'].shift(1).fillna(0)
        
        # Calculate returns
        df['returns'] = df['close'].pct_change()
        df['strategy_returns'] = df['position'] * df['returns'] * position_size
        
        # Calculate portfolio value
        df['portfolio_value'] = initial_capital * (1 + df['strategy_returns']).cumprod()
        
        return df.dropna()
    
    def rsi_strategy(self, rsi_period, oversold_level, overbought_level, initial_capital, position_size):
        """RSI Mean Reversion Strategy"""
        df = self.data.copy()
        
        # Calculate RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['rsi'] < oversold_level, 'signal'] = 1  # Buy when oversold
        df.loc[df['rsi'] > overbought_level, 'signal'] = -1  # Sell when overbought
        
        # Calculate positions
        df['position'] = df['signal'].shift(1).fillna(0)
        
        # Calculate returns
        df['returns'] = df['close'].pct_change()
        df['strategy_returns'] = df['position'] * df['returns'] * position_size
        
        # Calculate portfolio value
        df['portfolio_value'] = initial_capital * (1 + df['strategy_returns']).cumprod()
        
        return df.dropna()
    
    def calculate_metrics(self, df):
        """Calculate performance metrics"""
        total_return = (df['portfolio_value'].iloc[-1] / df['portfolio_value'].iloc[0]) - 1
        
        # Sharpe ratio (assuming 0% risk-free rate)
        sharpe_ratio = df['strategy_returns'].mean() / df['strategy_returns'].std() * np.sqrt(252)
        
        # Maximum drawdown
        rolling_max = df['portfolio_value'].expanding().max()
        drawdown = (df['portfolio_value'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Win rate
        winning_trades = len(df[df['strategy_returns'] > 0])
        total_trades = len(df[df['strategy_returns'] != 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        return {
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades
        }