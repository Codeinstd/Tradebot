# features/indicators.py
from turtle import st

import pandas as pd

def add_indicators(df):
    df['returns'] = df['close'].pct_change()
    df['ma_10'] = df['close'].rolling(10).mean()
    df['ma_50'] = df['close'].rolling(50).mean()

    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))

    return df.dropna()

# features/indicators.py

def add_advanced_indicators(df):
    df['returns'] = df['close'].pct_change()

    # Moving averages
    df['ma_10'] = df['close'].rolling(10).mean()
    df['ma_50'] = df['close'].rolling(50).mean()

    # Volatility
    df['volatility'] = df['close'].rolling(10).std()

    # Momentum
    df['momentum'] = df['close'] - df['close'].shift(10)

    # Volume signal
    df['volume_ma'] = df['volume'].rolling(10).mean()
    df['volume_spike'] = df['volume'] / df['volume_ma']

    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))

    return df.dropna()

@st.cache_data
def get_features(df):
    return add_advanced_indicators(df)