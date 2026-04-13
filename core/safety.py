# core/safety.py
last_signal = None

def should_execute(signal):
    global last_signal

    if signal == last_signal:
        return False

    last_signal = signal
    return True