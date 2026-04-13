# run_bot.py
import time
from core.engine import run_engine
from core.trader import process_trade
from core.safety import should_execute

SYMBOL = "BTC/USDT"
BALANCE = 1000  # simulate first

while True:
    df, signal, confidence = run_engine(SYMBOL)

    if should_execute(signal):
        process_trade(signal, confidence, SYMBOL, BALANCE)

    time.sleep(300)  # every 5 minutes