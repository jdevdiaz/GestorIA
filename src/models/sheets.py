"""
Cliente para Google Sheets usando gspread.
"""
import uuid
import json
from datetime import datetime, timezone
import gspread
from google.oauth2.service_account import Credentials
from config.settings import GOOGLE_SHEET_ID, GOOGLE_CREDENTIALS

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_sheet():
    """Retorna la hoja principal de GestorIA."""
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open_by_key(GOOGLE_SHEET_ID).sheet1

def insertar_registro(categoria: str, mensaje: str, datos: dict,
                       etiquetas: list, usuario_id: str) -> str:
    """Inserta una fila en Google Sheets y retorna el id generado."""
    sheet = get_sheet()
    row_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now(timezone.utc).isoformat()
    sheet.append_row([
        row_id,
        timestamp,
        categoria,
        mensaje,
        json.dumps(datos, ensure_ascii=False),
        ", ".join(etiquetas),
        usuario_id
    ])
    return row_id

def obtener_registros(limit: int = 200) -> list[dict]:
    """Retorna los últimos registros como lista de dicts."""
    sheet = get_sheet()
    records = sheet.get_all_records()
    return records[-limit:]
