# core/retry.py
import time


def retry(func, retries=3, delay=2):

    

    for i in range(retries):
        try:
            return func()
        except Exception as e:
            time.sleep(delay)
            
    raise Exception("Max retries exceeded")
    
    