import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px

class ChartVisualizer:
    @staticmethod
    def create_candlestick_chart(df, title="Price Chart"):
        """Create candlestick chart"""
        fig = go.Figure(data=[go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name="OHLC"
        )])
        
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Price (₹)",
            xaxis_rangeslider_visible=False,
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_price_with_indicators(df):
        """Create price chart with technical indicators"""
        fig = make_subplots(rows=1, cols=1)
        
        # Candlestick
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name="OHLC"
        ))
        
        # Moving averages
        if 'ma_20' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['ma_20'],
                mode='lines', name='MA 20',
                line=dict(color='blue', width=1)
            ))
        
        if 'ma_50' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['ma_50'],
                mode='lines', name='MA 50',
                line=dict(color='orange', width=1)
            ))
        
        # Bollinger Bands
        if all(col in df.columns for col in ['bb_upper', 'bb_lower']):
            fig.add_trace(go.Scatter(
                x=df.index, y=df['bb_upper'],
                mode='lines', name='BB Upper',
                line=dict(color='gray', width=1)
            ))
            fig.add_trace(go.Scatter(
                x=df.index, y=df['bb_lower'],
                mode='lines', name='BB Lower',
                line=dict(color='gray', width=1),
                fill='tonexty', fillcolor='rgba(128,128,128,0.1)'
            ))
        
        fig.update_layout(
            title="Price Chart with Technical Indicators",
            xaxis_title="Date",
            yaxis_title="Price (₹)",
            xaxis_rangeslider_visible=False
        )
        
        return fig
    
    @staticmethod
    def create_rsi_chart(df):
        """Create RSI chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df.index, y=df['rsi'],
            mode='lines', name='RSI',
            line=dict(color='purple', width=2)
        ))
        
        # Add overbought/oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
        fig.add_hline(y=50, line_dash="dot", line_color="gray", annotation_text="Neutral")
        
        fig.update_layout(
            title="RSI (Relative Strength Index)",
            xaxis_title="Date",
            yaxis_title="RSI",
            yaxis=dict(range=[0, 100])
        )
        
        return fig
    
    @staticmethod
    def create_macd_chart(df):
        """Create MACD chart"""
        fig = make_subplots(rows=2, cols=1, 
                           subplot_titles=['MACD Line', 'MACD Histogram'],
                           vertical_spacing=0.1)
        
        # MACD Line
        fig.add_trace(go.Scatter(
            x=df.index, y=df['macd'],
            mode='lines', name='MACD',
            line=dict(color='blue', width=2)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df.index, y=df['macd_signal'],
            mode='lines', name='Signal',
            line=dict(color='red', width=2)
        ), row=1, col=1)
        
        # MACD Histogram
        colors = ['green' if val >= 0 else 'red' for val in df['macd_histogram']]
        fig.add_trace(go.Bar(
            x=df.index, y=df['macd_histogram'],
            name='Histogram',
            marker_color=colors
        ), row=2, col=1)
        
        fig.update_layout(
            title="MACD Analysis",
            showlegend=True
        )
        
        return fig