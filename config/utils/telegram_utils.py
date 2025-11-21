import requests
from django.conf import settings

# Bot tokeningizni shu yerga yozing yoki settings.py dan oling
BOT_TOKEN = "SIZNING_BOT_TOKENINGIZ_BU_YERGA"

def send_telegram_message(chat_id, text):
    if not chat_id:
        return
        
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    
    try:
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        print(f"Telegram xatolik: {e}")