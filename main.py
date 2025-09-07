# main.py - Main Streamlit Application
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

# Import custom modules
from src.breeze_api import BreezeConnector
from src.data_processor import DataProcessor
from src.backtester import BacktestEngine
from src.indicators import TechnicalIndicators
from src.visualizer import ChartVisualizer

# Page configuration
st.set_page_config(
    page_title="Trading Analysis & Backtesting",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'api_connector' not in st.session_state:
    st.session_state.api_connector = None
if 'current_data' not in st.session_state:
    st.session_state.current_data = None
if 'backtest_results' not in st.session_state:
    st.session_state.backtest_results = None

def main():
    st.title("📈 Trading Analysis & Backtesting Platform")
    st.markdown("---")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("🧭 Navigation")
        page = st.selectbox(
            "Select Page",
            ["🔐 Authentication", "📊 Data Explorer", "📈 Technical Analysis", "🔄 Backtesting", "💼 Portfolio Analysis"]
        )
        
        st.markdown("---")
        
        # Authentication status
        if st.session_state.authenticated:
            st.success("✅ Connected to Breeze API")
            if st.button("🔓 Disconnect"):
                st.session_state.authenticated = False
                st.session_state.api_connector = None
                st.success("Disconnected from Breeze API")
                st.rerun()
        else:
            st.warning("⚠️ Not authenticated")
        
        # Data status
        if st.session_state.current_data is not None:
            st.info(f"📊 Data loaded: {len(st.session_state.current_data)} records")
        else:
            st.info("📊 No data loaded")
        
        st.markdown("---")
        st.markdown("### 🔗 Quick Links")
        st.markdown("- [ICICI Breeze Portal](https://api.icicidirect.com/)")
        st.markdown("- [Documentation](https://github.com/your-repo)")
    
    # Route to different pages
    if page == "🔐 Authentication":
        authentication_page()
    elif page == "📊 Data Explorer":
        if check_authentication():
            data_explorer_page()
    elif page == "📈 Technical Analysis":
        if check_authentication():
            technical_analysis_page()
    elif page == "🔄 Backtesting":
        if check_authentication():
            backtesting_page()
    elif page == "💼 Portfolio Analysis":
        if check_authentication():
            portfolio_analysis_page()

def check_authentication():
    """Check if user is authenticated"""
    if not st.session_state.authenticated:
        st.error("🚫 Please authenticate first using the Authentication page")
        st.info("👈 Go to the Authentication page in the sidebar to connect to Breeze API")
        return False
    return True

def authentication_page():
    """Handle Breeze API authentication"""
    st.header("🔐 ICICI Breeze API Authentication")
    st.markdown("Connect to ICICI Direct Breeze API to access live market data")
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("📝 API Credentials")
        st.markdown("Enter your Breeze API credentials below:")
        
        with st.form("auth_form"):
            api_key = st.text_input("🔑 API Key", type="password", help="Your Breeze API Key")
            api_secret = st.text_input("🔐 API Secret", type="password", help="Your Breeze API Secret")
            session_token = st.text_input("🎫 Session Token", type="password", help="Your Breeze Session Token")
            
            submit_button = st.form_submit_button("🚀 Connect to Breeze API", use_container_width=True)
            
            if submit_button:
                if api_key and api_secret and session_token:
                    with st.spinner("🔄 Connecting to Breeze API..."):
                        try:
                            # Initialize Breeze connector
                            connector = BreezeConnector(api_key, api_secret, session_token)
                            if connector.authenticate():
                                st.session_state.api_connector = connector
                                st.session_state.authenticated = True
                                st.success("✅ Successfully connected to Breeze API!")
                                st.balloons()
                                st.rerun()
                            else:
                                st.error("❌ Authentication failed. Please check your credentials.")
                        except Exception as e:
                            st.error(f"💥 Error connecting to API: {str(e)}")
                else:
                    st.warning("⚠️ Please enter all required credentials")
    
    with col2:
        st.subheader("📋 Setup Instructions")
        st.markdown("""
        **Step-by-step setup:**
        
        1. 🌐 Visit [ICICI Breeze Portal](https://api.icicidirect.com/)
        2. 📝 Register your application
        3. 🔑 Get your API credentials
        4. 🎫 Generate a session token
        5. 🔌 Enter credentials and connect
        
        **App Registration Details:**
        - **App Name:** Personal Trading Analysis
        - **Redirect URL:** Your current IP address
        """)
        
        if st.button("🌐 Get My Current IP", help="Opens whatismyipaddress.com"):
            st.markdown("[Click here to get your current IP](https://whatismyipaddress.com/)")
        
        st.markdown("---")
        st.info("💡 **Tip:** For production use, deploy to Streamlit Cloud and use the static IP address.")

def data_explorer_page():
    """Data exploration and fetching"""
    st.header("📊 Market Data Explorer")
    st.markdown("Fetch and explore historical market data from ICICI Breeze API")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.subheader("⚙️ Data Parameters")
        
        with st.form("data_fetch_form"):
            # Stock selection
            stock_symbol = st.text_input("📈 Stock Symbol", value="RELIANCE", help="Enter NSE stock symbol (e.g., RELIANCE, TCS, INFY)")
            
            # Date range
            col_start, col_end = st.columns(2)
            with col_end:
                end_date = st.date_input("📅 End Date", value=datetime.now().date())
            with col_start:
                start_date = st.date_input("📅 Start Date", value=end_date - timedelta(days=365))
            
            # Timeframe
            timeframe = st.selectbox(
                "⏱️ Timeframe",
                ["1minute", "5minute", "30minute", "1day", "1week", "1month"],
                index=3,
                help="Select the data timeframe"
            )
            
            fetch_button = st.form_submit_button("🔄 Fetch Data", use_container_width=True)
            
            if fetch_button:
                if start_date >= end_date:
                    st.error("❌ Start date must be before end date")
                else:
                    with st.spinner(f"📡 Fetching data for {stock_symbol}..."):
                        try:
                            # Fetch data using Breeze API
                            data = st.session_state.api_connector.get_historical_data(
                                stock_symbol, start_date, end_date, timeframe
                            )
                            st.session_state.current_data = data
                            st.success(f"✅ Fetched {len(data)} records for {stock_symbol}")
                            st.rerun()
                        except Exception as e:
                            st.error(f"💥 Error fetching data: {str(e)}")
        
        # Sample data option
        st.markdown("---")
        st.subheader("🧪 Sample Data")
        if st.button("📊 Load Sample Data", help="Load sample data for testing"):
            from utils import load_sample_data
            st.session_state.current_data = load_sample_data()
            st.success("✅ Sample data loaded!")
            st.rerun()
    
    with col2:
        if st.session_state.current_data is not None:
            data = st.session_state.current_data
            
            # Display basic info
            st.subheader("📋 Data Overview")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("📊 Records", len(data))
            with col2:
                date_range = f"{data.index[0].date()} to {data.index[-1].date()}"
                st.metric("📅 Date Range", "", delta=date_range)
            with col3:
                latest_price = data['close'].iloc[-1]
                st.metric("💰 Latest Price", f"₹{latest_price:.2f}")
            with col4:
                if len(data) > 1:
                    price_change = data['close'].iloc[-1] - data['close'].iloc[-2]
                    st.metric("📈 Change", f"₹{price_change:.2f}", delta=f"{price_change:.2f}")
                else:
                    st.metric("📈 Change", "N/A")
            
            # Price chart
            st.subheader("📈 Price Chart")
            visualizer = ChartVisualizer()
            fig = visualizer.create_candlestick_chart(data, title=f"{stock_symbol if 'stock_symbol' in locals() else 'Stock'} Price Chart")
            st.plotly_chart(fig, use_container_width=True)
            
            # Volume chart
            st.subheader("📊 Volume Chart")
            vol_fig = go.Figure()
            vol_fig.add_trace(go.Bar(
                x=data.index,
                y=data['volume'],
                name='Volume',
                marker_color='lightblue'
            ))
            vol_fig.update_layout(
                title="Trading Volume",
                xaxis_title="Date",
                yaxis_title="Volume",
                showlegend=False
            )
            st.plotly_chart(vol_fig, use_container_width=True)
            
            # Statistics
            st.subheader("📊 Statistical Summary")
            stats_df = data[['open', 'high', 'low', 'close', 'volume']].describe()
            st.dataframe(stats_df, use_container_width=True)
            
            # Raw data
            with st.expander("📋 View Raw Data"):
                st.dataframe(data.tail(50), use_container_width=True)
                
                # Download button
                csv = data.to_csv()
                st.download_button(
                    label="📥 Download Data as CSV",
                    data=csv,
                    file_name=f"{stock_symbol if 'stock_symbol' in locals() else 'data'}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("📊 No data loaded. Please fetch data using the parameters on the left.")
            st.markdown("""
            **To get started:**
            1. 📝 Enter a stock symbol (e.g., RELIANCE, TCS)
            2. 📅 Select date range
            3. ⏱️ Choose timeframe
            4. 🔄 Click 'Fetch Data'
            """)

def technical_analysis_page():
    """Technical analysis tools"""
    st.header("📈 Technical Analysis")
    st.markdown("Analyze stocks using technical indicators and chart patterns")
    
    if st.session_state.current_data is None:
        st.warning("⚠️ Please fetch data first from the Data Explorer page")
        st.info("👈 Go to Data Explorer to load market data")
        return
    
    data = st.session_state.current_data
    indicators = TechnicalIndicators()
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.subheader("⚙️ Indicator Settings")
        
        # Moving Averages
        with st.expander("📊 Moving Averages", expanded=True):
            ma_short = st.number_input("🔵 Short MA Period", value=20, min_value=1, max_value=200)
            ma_long = st.number_input("🔴 Long MA Period", value=50, min_value=1, max_value=200)
        
        # RSI
        with st.expander("📈 RSI Settings"):
            rsi_period = st.number_input("RSI Period", value=14, min_value=2, max_value=100)
            rsi_overbought = st.number_input("Overbought Level", value=70, min_value=50, max_value=90)
            rsi_oversold = st.number_input("Oversold Level", value=30, min_value=10, max_value=50)
        
        # MACD
        with st.expander("📊 MACD Settings"):
            macd_fast = st.number_input("MACD Fast", value=12, min_value=1, max_value=50)
            macd_slow = st.number_input("MACD Slow", value=26, min_value=1, max_value=100)
            macd_signal = st.number_input("MACD Signal", value=9, min_value=1, max_value=50)
        
        # Bollinger Bands
        with st.expander("📊 Bollinger Bands"):
            bb_period = st.number_input("BB Period", value=20, min_value=1, max_value=100)
            bb_std = st.number_input("BB Std Dev", value=2.0, min_value=0.1, max_value=5.0, step=0.1)
        
        if st.button("🔄 Update Indicators", use_container_width=True):
            st.rerun()
    
    with col2:
        # Calculate indicators
        try:
            data_with_indicators = indicators.add_all_indicators(
                data, ma_short, ma_long, rsi_period, 
                macd_fast, macd_slow, macd_signal, bb_period, bb_std
            )
            
            # Create visualizer
            visualizer = ChartVisualizer()
            
            # Main price chart with indicators
            st.subheader("📈 Price Chart with Technical Indicators")
            price_fig = visualizer.create_price_with_indicators(data_with_indicators)
            st.plotly_chart(price_fig, use_container_width=True)
            
            # Indicator charts in tabs
            tab1, tab2, tab3 = st.tabs(["📊 RSI", "📈 MACD", "📋 Summary"])
            
            with tab1:
                rsi_fig = visualizer.create_rsi_chart(data_with_indicators)
                st.plotly_chart(rsi_fig, use_container_width=True)
                
                # RSI signals
                latest_rsi = data_with_indicators['rsi'].iloc[-1]
                if latest_rsi > rsi_overbought:
                    st.error(f"🔴 RSI Signal: OVERBOUGHT ({latest_rsi:.2f})")
                elif latest_rsi < rsi_oversold:
                    st.success(f"🟢 RSI Signal: OVERSOLD ({latest_rsi:.2f})")
                else:
                    st.info(f"🔵 RSI Signal: NEUTRAL ({latest_rsi:.2f})")
            
            with tab2:
                macd_fig = visualizer.create_macd_chart(data_with_indicators)
                st.plotly_chart(macd_fig, use_container_width=True)
                
                # MACD signals
                latest_macd = data_with_indicators['macd'].iloc[-1]
                latest_signal = data_with_indicators['macd_signal'].iloc[-1]
                if latest_macd > latest_signal:
                    st.success("🟢 MACD Signal: BULLISH")
                else:
                    st.error("🔴 MACD Signal: BEARISH")
            
            with tab3:
                # Technical summary
                st.subheader("📋 Technical Summary")
                
                # Moving average signals
                latest_price = data_with_indicators['close'].iloc[-1]
                latest_ma_short = data_with_indicators[f'ma_{ma_short}'].iloc[-1]
                latest_ma_long = data_with_indicators[f'ma_{ma_long}'].iloc[-1]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if latest_price > latest_ma_short:
                        st.success(f"🟢 Price > MA{ma_short}")
                    else:
                        st.error(f"🔴 Price < MA{ma_short}")
                
                with col2:
                    if latest_ma_short > latest_ma_long:
                        st.success(f"🟢 MA{ma_short} > MA{ma_long}")
                    else:
                        st.error(f"🔴 MA{ma_short} < MA{ma_long}")
                
                with col3:
                    if latest_price > latest_ma_long:
                        st.success(f"🟢 Price > MA{ma_long}")
                    else:
                        st.error(f"🔴 Price < MA{ma_long}")
                
                # Current values table
                st.subheader("📊 Current Indicator Values")
                current_values = {
                    'Indicator': ['Price', f'MA {ma_short}', f'MA {ma_long}', 'RSI', 'MACD', 'MACD Signal'],
                    'Value': [
                        f"₹{latest_price:.2f}",
                        f"₹{latest_ma_short:.2f}",
                        f"₹{latest_ma_long:.2f}",
                        f"{latest_rsi:.2f}",
                        f"{latest_macd:.4f}",
                        f"{latest_signal:.4f}"
                    ]
                }
                st.table(pd.DataFrame(current_values))
        
        except Exception as e:
            st.error(f"💥 Error calculating indicators: {str(e)}")

def backtesting_page():
    """Backtesting functionality"""
    st.header("🔄 Strategy Backtesting")
    st.markdown("Test your trading strategies on historical data")
    
    if st.session_state.current_data is None:
        st.warning("⚠️ Please fetch data first from the Data Explorer page")
        st.info("👈 Go to Data Explorer to load market data")
        return
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.subheader("⚙️ Strategy Configuration")
        
        with st.form("backtest_form"):
            strategy_type = st.selectbox(
                "📊 Strategy Type",
                ["Moving Average Crossover", "RSI Mean Reversion", "Bollinger Bands Squeeze"],
                help="Select the trading strategy to backtest"
            )
            
            # Common parameters
            initial_capital = st.number_input("💰 Initial Capital (₹)", value=100000, min_value=1000, step=1000)
            position_size = st.slider("📊 Position Size (%)", min_value=1, max_value=100, value=10, help="Percentage of capital to use per trade")
            
            st.markdown("---")
            
            # Strategy-specific parameters
            if strategy_type == "Moving Average Crossover":
                st.markdown("**📈 MA Crossover Parameters**")
                fast_ma = st.number_input("🔵 Fast MA Period", value=10, min_value=1, max_value=100)
                slow_ma = st.number_input("🔴 Slow MA Period", value=30, min_value=1, max_value=200)
                
            elif strategy_type == "RSI Mean Reversion":
                st.markdown("**📊 RSI Parameters**")
                rsi_period = st.number_input("RSI Period", value=14, min_value=2, max_value=100)
                rsi_oversold = st.number_input("Oversold Level", value=30, min_value=10, max_value=50)
                rsi_overbought = st.number_input("Overbought Level", value=70, min_value=50, max_value=90)
            
            run_backtest = st.form_submit_button("🚀 Run Backtest", use_container_width=True)
            
            if run_backtest:
                with st.spinner(f"🔄 Running {strategy_type} backtest..."):
                    try:
                        backtest_engine = BacktestEngine(st.session_state.current_data)
                        
                        if strategy_type == "Moving Average Crossover":
                            results = backtest_engine.ma_crossover_strategy(
                                fast_ma, slow_ma, initial_capital, position_size/100
                            )
                        elif strategy_type == "RSI Mean Reversion":
                            results = backtest_engine.rsi_strategy(
                                rsi_period, rsi_oversold, rsi_overbought, 
                                initial_capital, position_size/100
                            )
                        
                        st.session_state.backtest_results = results
                        st.success("✅ Backtest completed successfully!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"💥 Error running backtest: {str(e)}")
    
    with col2:
        if st.session_state.backtest_results is not None:
            results = st.session_state.backtest_results
            
            # Performance metrics
            st.subheader("📊 Performance Metrics")
            
            # Calculate metrics
            initial_value = results['portfolio_value'].iloc[0]
            final_value = results['portfolio_value'].iloc[-1]
            total_return = ((final_value / initial_value) - 1) * 100
            
            # Calculate additional metrics
            returns = results['strategy_returns'].dropna()
            if len(returns) > 0:
                win_rate = len(returns[returns > 0]) / len(returns[returns != 0]) * 100 if len(returns[returns != 0]) > 0 else 0
                avg_return = returns.mean() * 100
                volatility = returns.std() * 100
                sharpe_ratio = avg_return / volatility * np.sqrt(252) if volatility != 0 else 0
                
                # Drawdown
                peak = results['portfolio_value'].expanding().max()
                drawdown = (results['portfolio_value'] - peak) / peak * 100
                max_drawdown = drawdown.min()
            else:
                win_rate = avg_return = volatility = sharpe_ratio = max_drawdown = 0
            
            # Display metrics in columns
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("💰 Total Return", f"{total_return:.2f}%", 
                         delta=f"₹{final_value - initial_value:,.0f}")
            with col2:
                total_trades = len(results[results['signal'] != 0])
                st.metric("📊 Total Trades", total_trades)
            with col3:
                st.metric("🎯 Win Rate", f"{win_rate:.1f}%")
            with col4:
                st.metric("📉 Max Drawdown", f"{max_drawdown:.2f}%")
            
            # Additional metrics
            col5, col6, col7, col8 = st.columns(4)
            with col5:
                st.metric("📈 Avg Return", f"{avg_return:.3f}%")
            with col6:
                st.metric("📊 Volatility", f"{volatility:.2f}%")
            with col7:
                st.metric("⚡ Sharpe Ratio", f"{sharpe_ratio:.2f}")
            with col8:
                st.metric("💰 Final Value", f"₹{final_value:,.0f}")
            
            # Charts in tabs
            tab1, tab2, tab3 = st.tabs(["📈 Equity Curve", "📊 Drawdown", "📋 Trade Analysis"])
            
            with tab1:
                # Equity curve
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=results.index,
                    y=results['portfolio_value'],
                    mode='lines',
                    name='Portfolio Value',
                    line=dict(color='blue', width=2)
                ))
                
                # Add buy/sell signals
                buy_signals = results[results['signal'] == 1]
                sell_signals = results[results['signal'] == -1]
                
                if len(buy_signals) > 0:
                    fig.add_trace(go.Scatter(
                        x=buy_signals.index,
                        y=buy_signals['portfolio_value'],
                        mode='markers',
                        name='Buy Signal',
                        marker=dict(color='green', size=8, symbol='triangle-up')
                    ))
                
                if len(sell_signals) > 0:
                    fig.add_trace(go.Scatter(
                        x=sell_signals.index,
                        y=sell_signals['portfolio_value'],
                        mode='markers',
                        name='Sell Signal',
                        marker=dict(color='red', size=8, symbol='triangle-down')
                    ))
                
                fig.update_layout(
                    title="Portfolio Equity Curve",
                    xaxis_title="Date",
                    yaxis_title="Portfolio Value (₹)",
                    showlegend=True
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with tab2:
                # Drawdown chart
                fig_dd = go.Figure()
                fig_dd.add_trace(go.Scatter(
                    x=results.index,
                    y=drawdown,
                    fill='tonexty',
                    mode='lines',
                    name='Drawdown',
                    line=dict(color='red'),
                    fillcolor='rgba(255,0,0,0.3)'
                ))
                fig_dd.update_layout(
                    title="Portfolio Drawdown",
                    xaxis_title="Date",
                    yaxis_title="Drawdown (%)",
                    showlegend=False
                )
                st.plotly_chart(fig_dd, use_container_width=True)
            
            with tab3:
                # Trade analysis
                trades = results[results['signal'] != 0].copy()
                if len(trades) > 0:
                    st.subheader("📊 Recent Trades")
                    trade_data = trades[['close', 'signal', 'portfolio_value']].tail(10)
                    trade_data['Signal Type'] = trade_data['signal'].map({1: 'BUY', -1: 'SELL', 0: 'HOLD'})
                    st.dataframe(trade_data[['close', 'Signal Type', 'portfolio_value']], use_container_width=True)
                else:
                    st.info("No trades generated with current strategy parameters")
                
                # Monthly returns heatmap (if enough data)
                if len(results) > 30:
                    monthly_returns = results['strategy_returns'].resample('M').sum() * 100
                    if len(monthly_returns) > 1:
                        st.subheader("📅 Monthly Returns (%)")
                        fig_heatmap = px.bar(
                            x=monthly_returns.index.strftime('%Y-%m'),
                            y=monthly_returns.values,
                            title="Monthly Returns"
                        )
                        fig_heatmap.update_layout(xaxis_title="Month", yaxis_title="Return (%)")
                        st.plotly_chart(fig_heatmap, use_container_width=True)
        else:
            st.info("📊 No backtest results available. Configure strategy parameters and run a backtest.")
            st.markdown("""
            **Available Strategies:**
            
            1. **📈 Moving Average Crossover**
               - Buy when fast MA crosses above slow MA
               - Sell when fast MA crosses below slow MA
            
            2. **📊 RSI Mean Reversion**
               - Buy when RSI drops below oversold level
               - Sell when RSI rises above overbought level
            
            3. **📊 Bollinger Bands Squeeze** *(Coming Soon)*
               - Buy when price touches lower band
               - Sell when price touches upper band
            """)

def portfolio_analysis_page():
    """Portfolio analysis and optimization"""
    st.header("💼 Portfolio Analysis")
    st.markdown("Advanced portfolio analysis and optimization tools")
    
    # Coming soon message
    st.info("🚧 Portfolio analysis features are coming soon!")
    
    st.markdown("""
    **Planned Features:**
    
    - 📊 **Multi-Asset Portfolio Tracking**
    - 📈 **Risk-Return Analysis**
    - 🎯 **Portfolio Optimization**
    - 📉 **Value at Risk (VaR) Calculations**
    - 📋 **Asset Allocation Analysis**
    - 🔄 **Rebalancing Recommendations**
    - 📊 **Performance Attribution**
    - 📈 **Benchmark Comparison**
    """)
    
    # Placeholder for future development
    with st.expander("🧪 Experimental Features"):
        st.write("This section will contain experimental portfolio analysis tools.")
        
        if st.button("📊 Generate Sample Portfolio Report"):
            st.success("✅ Sample report generation would happen here!")
            
            # Sample metrics display
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Portfolio Value", "₹5,00,000")
            with col2:
                st.metric("Total Return", "12.5%", delta="2.3%")
            with col3:
                st.metric("Sharpe Ratio", "1.85")
            with col4:
                st.metric("Max Drawdown", "-8.2%")

if __name__ == "__main__":
    # Add custom CSS for better styling
    st.markdown("""
    <style>
    .main > div {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        border: 1px solid #e0e0e0;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stAlert > div {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    div[data-testid="stSelectbox"] > div > div > div {
        background-color: white;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1rem;
        font-weight: 500;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Run the main application
    main()