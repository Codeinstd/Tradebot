# core/engine.py
from data.crypto_data import fetch_crypto
from features.indicators import add_indicators
from models.model import train_model
from strategy.strategy import generate_signal

def run_engine(symbol="BTC/USDT"):
    df = fetch_crypto(symbol)
    df = add_indicators(df)

    model = train_model(df)
    signal = generate_signal(df, model)

    confidence = model.predict_proba(
        df[['returns','ma_10','ma_50','rsi']].iloc[-1:]
    )[0].max()

    return df, signal, confidence

# core/engine.py

from models.xgb_model import train_xgb_model
from strategy.xgb_strategy import generate_signal_xgb
from features.indicators import add_advanced_indicators

def run_engine(symbol="BTC/USDT"):
    df = fetch_crypto(symbol)
    df = add_advanced_indicators(df)

    model, features = train_xgb_model(df)
    signal, confidence = generate_signal_xgb(df, model, features)

    return df, signal, confidence