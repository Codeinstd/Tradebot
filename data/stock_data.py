# data/crypto_data.py
import ccxt
import pandas as pd

exchange = ccxt.binance()

def fetch_crypto(symbol="BTC/USDT", timeframe="1h", limit=500):
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
    df = pd.DataFrame(ohlcv, columns=["time","open","high","low","close","volume"])
    df["time"] = pd.to_datetime(df["time"], unit="ms")
    return df