import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN   = os.getenv("TELEGRAM_BOT_TOKEN")
ANTHROPIC_API_KEY    = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY       = os.getenv("OPENAI_API_KEY")
GOOGLE_SHEET_ID      = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_CREDENTIALS   = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
USER_TELEGRAM_ID     = os.getenv("USER_TELEGRAM_ID")

CATEGORIAS = ["TAREA", "NOTA", "GASTO", "INGRESO", "LINK", "PREGUNTA"]
SHEET_HEADERS = [
    "id", "timestamp", "categoria", "mensaje_original",
    "dato_extraido_json", "etiquetas", "usuario_id"
]
LLM_MODEL = "claude-sonnet-4-20250514"
MAX_HISTORIAL = 20
