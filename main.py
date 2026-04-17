# main.py
from data.crypto_data import fetch_crypto
from features.indicators import add_indicators
from models.model import train_model
from strategy.strategy import generate_signal
from alerts import send_alert

df = fetch_crypto()
df = add_indicators(df)

model = train_model(df)

signal = generate_signal(df, model)
print("Signal:", signal)

# Send test alert
send_alert("Test message from your AI bot")


from core.logger import get_logger
log = get_logger("engine")

log.info("Engine started")

