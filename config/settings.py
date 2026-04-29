import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_CREDENTIALS = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
USER_TELEGRAM_ID = os.getenv("USER_TELEGRAM_ID")
GOOGLE_TASKS_TASKLIST_ID = os.getenv("GOOGLE_TASKS_TASKLIST_ID")

NOTIFICATION_CHECK_INTERVAL_MINUTES = int(
    os.getenv("NOTIFICATION_CHECK_INTERVAL_MINUTES", "30")
)

CATEGORIAS = ["TAREA", "NOTA", "GASTO", "INGRESO", "LINK", "PREGUNTA"]
SHEET_HEADERS = [
    "id",
    "timestamp",
    "categoria",
    "mensaje_original",
    "dato_extraido_json",
    "etiquetas",
    "usuario_id",
]
MAX_HISTORIAL = 20
