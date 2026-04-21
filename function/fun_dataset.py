import pandas as pd
import yfinance as yf
import streamlit as st
import os
import numpy as np


DATA_DIR = "data"


def get_downloaded_tickers():
    """Get list of downloaded tickers from data directory."""
    if not os.path.exists(DATA_DIR):
        return []
    return sorted([f[:-4] for f in os.listdir(DATA_DIR) if f.endswith('.csv')])


def _enrich(data):
    """Add derived base columns that don't depend on UI parameters."""
    data.index = pd.to_datetime(data.index, utc=True)
    data['Year'] = data.index.year
    start_price = data['Close'].iloc[0]
    data['Cumulative Returns'] = (data['Close'] - start_price) / start_price * 100
    year_start = data.groupby('Year')['Close'].transform('first')
    data['Cumulative Rreturns Y'] = (data['Close'] - year_start) / year_start * 100
    return data


@st.cache_data
def get_stock_data(symbol):
    """Load stock data from cache or download from yfinance."""
    os.makedirs(DATA_DIR, exist_ok=True)
    file_path = os.path.join(DATA_DIR, f"{symbol}.csv")

    if os.path.exists(file_path):
        data = pd.read_csv(file_path, index_col=0, parse_dates=True)
        return _enrich(data)

    try:
        ticker = yf.Ticker(symbol)
        historical_data = ticker.history(
            start="2005-01-01",
            end=pd.Timestamp.today().strftime("%Y-%m-%d")
        )
        if historical_data.empty:
            return pd.DataFrame()
        data = round(historical_data[['Open', 'High', 'Low', 'Close', 'Volume']], 2)
        data['Daily Returns'] = np.log(data['Close'] / data['Close'].shift(1)).dropna()
        data.to_csv(file_path)
        return _enrich(data)
    except Exception as e:
        raise ValueError(f"Failed to download data for {symbol}: {e}")
