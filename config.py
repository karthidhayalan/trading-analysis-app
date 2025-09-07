
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Configuration
    BREEZE_API_KEY = os.getenv('BREEZE_API_KEY')
    BREEZE_API_SECRET = os.getenv('BREEZE_API_SECRET')
    BREEZE_SESSION_TOKEN = os.getenv('BREEZE_SESSION_TOKEN')
    
    # Application Configuration
    DEFAULT_TIMEFRAME = '1day'
    DEFAULT_LOOKBACK_DAYS = 365
    
    # Backtesting Configuration
    DEFAULT_INITIAL_CAPITAL = 100000
    DEFAULT_POSITION_SIZE = 0.1  # 10%
    
    # Technical Indicator Defaults
    DEFAULT_MA_SHORT = 20
    DEFAULT_MA_LONG = 50
    DEFAULT_RSI_PERIOD = 14
    DEFAULT_MACD_FAST = 12
    DEFAULT_MACD_SLOW = 26
    DEFAULT_MACD_SIGNAL = 9
    DEFAULT_BB_PERIOD = 20
    DEFAULT_BB_STD = 2.0
