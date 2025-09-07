# Trading Analysis & Backtesting Platform

A comprehensive Streamlit application for trading analysis, technical indicators, and strategy backtesting using ICICI Direct Breeze API.

## Features

- **Market Data Explorer**: Fetch and visualize historical market data
- **Technical Analysis**: 20+ technical indicators with interactive charts
- **Strategy Backtesting**: Test trading strategies with detailed performance metrics
- **Portfolio Analysis**: Track and analyze portfolio performance (coming soon)

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd trading-analysis-app
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. ICICI Direct Breeze API Setup
1. Register your application with ICICI Direct Breeze
2. Get your API credentials:
   - API Key
   - API Secret
   - Session Token
3. For development, use your current public IP as redirect URL
4. For production, deploy to Streamlit Cloud and use the static IP

### 5. Run the Application
```bash
streamlit run main.py