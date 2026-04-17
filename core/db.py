# core/db.py
from multiprocessing.util import get_logger
import sqlite3

def get_conn():
    return sqlite3.connect("tradebot.db", check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS trades(
        id INTEGER PRIMARY KEY,
        time TEXT,
        symbol TEXT,
        action TEXT,
        price REAL,
        quantity REAL
    )
    """)
    conn.commit()
    conn.close()

def save_trade(trade):
    cursor.execute("""
    INSERT INTO trades VALUES (?, ?, ?, ?, ?)
    """, (
        trade["time"],
        trade["symbol"],
        trade["action"],
        trade["price"],
        trade["quantity"]
    ))
    conn.commit()

    

    from core.logger import get_logger
log = get_logger("engine")

log.info("Engine started")