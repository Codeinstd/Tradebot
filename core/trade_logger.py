# core/trade_logger.py
import pandas as pd
from datetime import datetime

def log_trade(symbol, action, price, quantity):

    trade = pd.DataFrame([{
        "time": datetime.utcnow(),
        "symbol": symbol,
        "action": action,
        "price": price,
        "quantity": quantity
    }])

    trade.to_csv("trades.csv", mode='a', header=False, index=False)