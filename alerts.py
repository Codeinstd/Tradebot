import requests
from urllib.parse import quote

from core import logger

# Telegram bot configuration
TELEGRAM_TOKEN = "8780563115:AAHw9RyDfGf-RI_oKW6cgX8VK1jZTdy_Tv8"
TELEGRAM_CHAT_ID = "7252027268"
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"


def send_alert(message: str) -> bool:
    """
    Send an alert message to Telegram.
    
    Args:
        message: The alert message to send
        
    Returns:
        True if message sent successfully, False otherwise
    """
    try:
        params = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(TELEGRAM_API_URL, json=params)
        response.raise_for_status()
        return response.json().get("ok", False)
    
    except Exception as e:
        print(f"Failed to send alert: {e}")
        logger.error(str(e))
        alert_error(str(e))
        return False
    
  
    
