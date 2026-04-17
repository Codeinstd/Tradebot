# core/safe_run.py
from core.logger import get_logger

log = get_logger("safety")

def safe_execute(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        log.exception(f"Error in {fn.__name__}: {e}")
        return None
    

    