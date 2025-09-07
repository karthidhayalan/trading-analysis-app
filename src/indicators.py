import pandas as pd
import numpy as np
import ta

class TechnicalIndicators:
    @staticmethod
    def moving_average(data, window):
        """Calculate simple moving average"""
        return data.rolling(window=window).mean()
    
    @staticmethod
    def exponential_moving_average(data, window):
        """Calculate exponential moving average"""
        return data.ewm(span=window).mean()
    
    @staticmethod
    def rsi(data, window=14):
        """Calculate RSI"""
        return ta.momentum.RSIIndicator(data, window=window).rsi()
    
    @staticmethod
    def macd(data, fast=12, slow=26, signal=9):
        """Calculate MACD"""
        macd_indicator = ta.trend.MACD(data, window_fast=fast, window_slow=slow, window_sign=signal)
        return {
            'macd': macd_indicator.macd(),
            'macd_signal': macd_indicator.macd_signal(),
            'macd_histogram': macd_indicator.macd_diff()
        }