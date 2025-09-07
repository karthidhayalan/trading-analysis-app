import pandas as pd
from datetime import datetime
from breeze_connect import BreezeConnect

class BreezeConnector:
    def __init__(self, api_key, api_secret, session_token):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session_token = session_token
        self.breeze = None
        
    def authenticate(self):
        """Authenticate with Breeze API"""
        try:
            self.breeze = BreezeConnect(api_key=self.api_key)
            self.breeze.generate_session(
                api_secret=self.api_secret,
                session_token=self.session_token
            )
            return True
        except Exception as e:
            print(f"Authentication error: {e}")
            return False
    
    def get_historical_data(self, symbol, from_date, to_date, interval="1day"):
        """Fetch historical data from Breeze API"""
        try:
            # Convert dates to string format required by Breeze
            from_date_str = from_date.strftime("%Y-%m-%dT07:00:00.000Z")
            to_date_str = to_date.strftime("%Y-%m-%dT07:00:00.000Z")
            
            response = self.breeze.get_historical_data(
                interval=interval,
                from_date=from_date_str,
                to_date=to_date_str,
                stock_code=symbol,
                exchange_code="NSE",
                product_type="cash"
            )
            
            # Convert to pandas DataFrame
            if response['Status'] == 200:
                data = response['Result']
                df = pd.DataFrame(data)
                
                # Process the data
                df['datetime'] = pd.to_datetime(df['datetime'])
                df.set_index('datetime', inplace=True)
                df = df.astype(float)
                
                # Rename columns to standard OHLCV format
                column_mapping = {
                    'open': 'open',
                    'high': 'high', 
                    'low': 'low',
                    'close': 'close',
                    'volume': 'volume'
                }
                df = df.rename(columns=column_mapping)
                
                return df[['open', 'high', 'low', 'close', 'volume']]
            else:
                raise Exception(f"API Error: {response.get('Error', 'Unknown error')}")
                
        except Exception as e:
            raise Exception(f"Error fetching historical data: {e}")