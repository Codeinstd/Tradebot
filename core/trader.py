# core/trader.py
from alerts.telegram_alert import send_alert
from execution.router import execute_trade
from risk.risk_manager import position_size


def process_trade(signal, confidence, symbol, balance):
    
    if confidence <= 0.65:
        return "No trade (low confidence)"

    amount = position_size(balance)

    if signal in ["buy", "sell"]:
        execute_trade("crypto", signal, symbol, amount)

        send_alert(f"""
EXECUTED TRADE

Asset: {symbol}
Action: {signal.upper()}
Confidence: {confidence:.2f}
Amount: {amount}



Your bot just moved.
""")
        