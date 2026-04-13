# data/crypto_data.py
import ccxt
import pandas as pd
import time

exchange = ccxt.binance()

def fetch_crypto(symbol="BTC/USDT", timeframe="1h", limit=500, retries=3):
    """Fetch OHLCV data with retry logic"""
    for attempt in range(retries):
        try:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=["time","open","high","low","close","volume"])
            df["time"] = pd.to_datetime(df["time"], unit="ms")
            return df
        except ccxt.NetworkError as e:
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to fetch crypto data after {retries} attempts: {str(e)}")
        except Exception as e:
            raise Exception(f"Error fetching crypto data: {str(e)}")