# core/trade_logger.py
import pandas as pd
from datetime import datetime
from core.db import get_conn

def log_trade(symbol, action, price, quantity):

    trade = pd.DataFrame([{
        "time": datetime.utcnow(),
        "symbol": symbol,
        "action": action,
        "price": price,
        "quantity": quantity
    }])

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO trades(time, symbol, action, price, quantity)
        VALUES (?, ?, ?, ?, ?)
    """, (datetime.utcnow().isoformat(), symbol, action, price, quantity))
    conn.commit()
    conn.close()

    trade.to_csv("trades.csv", mode='a', header=False, index=False)

