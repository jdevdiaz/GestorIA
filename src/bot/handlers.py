"""
Handlers del bot de Telegram.
En GestorIA el bot se gestiona principalmente desde n8n (webhook).
Este módulo es para pruebas locales y comandos directos.
"""
import requests
from config.settings import TELEGRAM_BOT_TOKEN

BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

def send_message(chat_id: str, text: str) -> dict:
    """Envía un mensaje de texto al usuario."""
    resp = requests.post(f"{BASE_URL}/sendMessage", json={
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    })
    return resp.json()

def set_webhook(url: str) -> dict:
    """Registra el webhook de n8n en Telegram."""
    resp = requests.post(f"{BASE_URL}/setWebhook", json={"url": url})
    return resp.json()

def get_webhook_info() -> dict:
    """Verifica el estado actual del webhook."""
    resp = requests.get(f"{BASE_URL}/getWebhookInfo")
    return resp.json()
