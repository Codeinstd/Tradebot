# core/model_manager.py
import time

last_trained = 0
MODEL_REFRESH = 3600  # 1 hour

def should_retrain():
    global last_trained
    now = time.time()

    if now - last_trained > MODEL_REFRESH:
        last_trained = now
        return True

    return False