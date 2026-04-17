# core/health.py
import time

LAST_RUN = time.time()

def heartbeat():
    global LAST_RUN
    LAST_RUN = time.time()

def is_alive(timeout=300):
    return (time.time() - LAST_RUN) < timeout