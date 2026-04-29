#!/bin/bash
# setup_gestoria.sh — crea todo lo que falta en GestorIA
set -e

echo "🚀 Creando estructura faltante de GestorIA..."

# ─── .gitignore ───────────────────────────────────────────────
cat > .gitignore << 'EOF'
venv/
.env
credentials.json
__pycache__/
*.pyc
*.pyo
.DS_Store
.streamlit/secrets.toml
data/raw/*
data/processed/*
!data/raw/.gitkeep
!data/processed/.gitkeep
EOF
echo "✅ .gitignore"

# ─── .env.example ─────────────────────────────────────────────
cat > .env.example << 'EOF'
# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# LLM — elige uno
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# Google Sheets
GOOGLE_SHEET_ID=your_google_sheet_id_here
GOOGLE_CREDENTIALS_FILE=credentials.json

# App
USER_TELEGRAM_ID=your_telegram_user_id_here
EOF
echo "✅ .env.example"

# ─── requirements.txt (completo) ──────────────────────────────
cat > requirements.txt << 'EOF'
streamlit>=1.32.0
gspread>=6.0.0
pandas>=2.0.0
python-dotenv>=1.0.0
requests>=2.31.0
google-auth>=2.28.0
google-auth-oauthlib>=1.2.0
pytest>=8.0.0
EOF
echo "✅ requirements.txt"

# ─── config/settings.py ───────────────────────────────────────
cat > config/settings.py << 'EOF'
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
EOF
echo "✅ config/settings.py"

# ─── config/prompts.py ────────────────────────────────────────
cat > config/prompts.py << 'EOF'
PROMPT_CLASIFICADOR = """
Eres un clasificador de mensajes para un asistente personal.
Clasifica el mensaje del usuario en UNA de estas categorías:
TAREA, NOTA, GASTO, INGRESO, LINK, PREGUNTA

Responde SOLO con JSON válido, sin texto adicional:
{
  "categoria": "CATEGORIA",
  "confianza": 0.95
}
"""

PROMPT_TAREA = """
Extrae la información de esta tarea en JSON:
{
  "titulo": "...",
  "fecha_limite": "YYYY-MM-DD o null",
  "prioridad": "alta|media|baja",
  "etiquetas": ["..."]
}
Mensaje: {mensaje}
"""

PROMPT_GASTO = """
Extrae la información de este gasto en JSON:
{
  "monto": 0,
  "moneda": "COP",
  "concepto": "...",
  "categoria_gasto": "transporte|comida|servicios|otro",
  "fecha": "YYYY-MM-DD o null"
}
Mensaje: {mensaje}
"""

PROMPT_INGRESO = """
Extrae la información de este ingreso en JSON:
{
  "monto": 0,
  "moneda": "COP",
  "fuente": "...",
  "fecha": "YYYY-MM-DD o null"
}
Mensaje: {mensaje}
"""

PROMPT_NOTA = """
Extrae la información de esta nota en JSON:
{
  "titulo": "...",
  "resumen": "...",
  "etiquetas": ["..."]
}
Mensaje: {mensaje}
"""

PROMPT_REPORTE_SEMANAL = """
Eres un asistente personal. Genera un reporte semanal ejecutivo
en texto plano (máx 300 palabras) basado en estos registros:

{registros}

Incluye: resumen de tareas, balance financiero, notas destacadas
y 3 recomendaciones accionables para la próxima semana.
"""
EOF
echo "✅ config/prompts.py"

# ─── src/__init__.py ──────────────────────────────────────────
touch src/__init__.py
touch src/bot/__init__.py
touch src/dashboard/__init__.py
touch src/flows/__init__.py
touch src/models/__init__.py
echo "✅ __init__.py en todos los módulos"

# ─── src/bot/handlers.py ──────────────────────────────────────
cat > src/bot/handlers.py << 'EOF'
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
EOF
echo "✅ src/bot/handlers.py"

# ─── src/models/llm.py ────────────────────────────────────────
cat > src/models/llm.py << 'EOF'
"""
Cliente para la API del LLM (Claude/GPT-4).
Usado por n8n vía HTTP o directamente desde Python.
"""
import json
import requests
from config.settings import ANTHROPIC_API_KEY, LLM_MODEL
from config.prompts import PROMPT_CLASIFICADOR

def clasificar_mensaje(mensaje: str) -> dict:
    """Clasifica un mensaje en una categoría usando el LLM."""
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    body = {
        "model": LLM_MODEL,
        "max_tokens": 100,
        "system": PROMPT_CLASIFICADOR,
        "messages": [{"role": "user", "content": mensaje}]
    }
    resp = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers, json=body
    )
    resp.raise_for_status()
    texto = resp.json()["content"][0]["text"]
    return json.loads(texto)

def extraer_entidades(mensaje: str, prompt_template: str) -> dict:
    """Extrae entidades de un mensaje usando el prompt de la categoría."""
    prompt = prompt_template.replace("{mensaje}", mensaje)
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    body = {
        "model": LLM_MODEL,
        "max_tokens": 300,
        "messages": [{"role": "user", "content": prompt}]
    }
    resp = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers, json=body
    )
    resp.raise_for_status()
    texto = resp.json()["content"][0]["text"]
    return json.loads(texto)
EOF
echo "✅ src/models/llm.py"

# ─── src/models/sheets.py ─────────────────────────────────────
cat > src/models/sheets.py << 'EOF'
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
EOF
echo "✅ src/models/sheets.py"

# ─── src/dashboard/app.py ─────────────────────────────────────
cat > src/dashboard/app.py << 'EOF'
"""
Dashboard de GestorIA — Streamlit
Ejecutar: streamlit run src/dashboard/app.py
"""
import streamlit as st
import pandas as pd
from src.models.sheets import obtener_registros

st.set_page_config(page_title="GestorIA Dashboard", page_icon="🧠", layout="wide")
st.title("🧠 GestorIA — Dashboard Personal")

@st.cache_data(ttl=60)
def cargar_datos():
    registros = obtener_registros()
    if not registros:
        return pd.DataFrame()
    df = pd.DataFrame(registros)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

df = cargar_datos()

if df.empty:
    st.warning("No hay registros aún. Empieza enviando mensajes al bot de Telegram.")
    st.stop()

# ── KPIs ──────────────────────────────────────────────────────
st.subheader("Resumen del período")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total registros", len(df))
col2.metric("Tareas",  len(df[df["categoria"] == "TAREA"]))
col3.metric("Notas",   len(df[df["categoria"] == "NOTA"]))
gastos = df[df["categoria"] == "GASTO"]
col4.metric("Registros financieros", len(gastos))

# ── Timeline ──────────────────────────────────────────────────
st.subheader("Actividad por día")
actividad = df.groupby([df["timestamp"].dt.date, "categoria"]).size().unstack(fill_value=0)
st.bar_chart(actividad)

# ── Finanzas ──────────────────────────────────────────────────
st.subheader("Balance financiero")
import json as _json

def extraer_monto(row):
    try:
        d = _json.loads(row["dato_extraido_json"])
        return float(d.get("monto", 0))
    except Exception:
        return 0.0

fin = df[df["categoria"].isin(["GASTO", "INGRESO"])].copy()
if not fin.empty:
    fin["monto"] = fin.apply(extraer_monto, axis=1)
    resumen = fin.groupby("categoria")["monto"].sum()
    st.bar_chart(resumen)
    balance = resumen.get("INGRESO", 0) - resumen.get("GASTO", 0)
    st.metric("Balance neto", f"${balance:,.0f} COP",
              delta_color="normal" if balance >= 0 else "inverse")

# ── Buscador ──────────────────────────────────────────────────
st.subheader("Buscar en historial")
query = st.text_input("Palabra clave")
if query:
    mask = df["mensaje_original"].str.contains(query, case=False, na=False)
    resultado = df[mask][["timestamp", "categoria", "mensaje_original"]]
    st.dataframe(resultado, use_container_width=True)
EOF
echo "✅ src/dashboard/app.py"

# ─── src/flows/pipeline.py ────────────────────────────────────
cat > src/flows/pipeline.py << 'EOF'
"""
Pipeline de procesamiento — versión Python del flujo n8n.
Útil para pruebas locales sin levantar n8n.
"""
from config.prompts import (PROMPT_TAREA, PROMPT_NOTA,
                             PROMPT_GASTO, PROMPT_INGRESO)
from src.models.llm import clasificar_mensaje, extraer_entidades
from src.models.sheets import insertar_registro

PROMPT_MAP = {
    "TAREA":   PROMPT_TAREA,
    "NOTA":    PROMPT_NOTA,
    "GASTO":   PROMPT_GASTO,
    "INGRESO": PROMPT_INGRESO,
}

def procesar_mensaje(mensaje: str, usuario_id: str) -> dict:
    """Clasifica, extrae entidades y persiste un mensaje."""
    clasificacion = clasificar_mensaje(mensaje)
    categoria = clasificacion["categoria"]

    datos = {}
    etiquetas = []

    if categoria in PROMPT_MAP:
        datos = extraer_entidades(mensaje, PROMPT_MAP[categoria])
        etiquetas = datos.pop("etiquetas", [])

    row_id = insertar_registro(categoria, mensaje, datos, etiquetas, usuario_id)

    return {
        "id": row_id,
        "categoria": categoria,
        "datos": datos,
        "respuesta": f"✅ {categoria} registrado (id: {row_id})"
    }
EOF
echo "✅ src/flows/pipeline.py"

# ─── n8n_workflows/ ───────────────────────────────────────────
mkdir -p n8n_workflows
cat > n8n_workflows/README.md << 'EOF'
# Flujos n8n de GestorIA

## Importar un flujo
1. Abre n8n en http://localhost:5678
2. Menú → Import from file
3. Selecciona el archivo .json correspondiente

## Archivos
- `flujo_maestro.json`       — recibe webhook, clasifica con LLM, enruta
- `flujos_categorias.json`   — subflujos TAREA / NOTA / GASTO / LINK / PREGUNTA
- `flujo_reporte_semanal.json` — cron lunes 8am, genera reporte narrativo

## Variables de entorno en n8n
Configura estas credenciales en n8n → Settings → Credentials:
- Telegram Bot API: TELEGRAM_BOT_TOKEN
- HTTP Request (LLM): ANTHROPIC_API_KEY
- Google Sheets: cuenta de servicio (credentials.json)
EOF

# Placeholders de los workflows (se reemplazan con exportaciones reales de n8n)
for f in flujo_maestro flujos_categorias flujo_reporte_semanal; do
  cat > n8n_workflows/${f}.json << EOJSON
{
  "name": "${f}",
  "nodes": [],
  "connections": {},
  "note": "Exporta este flujo desde n8n: Menu > Download"
}
EOJSON
done
echo "✅ n8n_workflows/"

# ─── tests/ ───────────────────────────────────────────────────
cat > tests/test_clasificador.py << 'EOF'
"""
Pruebas básicas del clasificador de intenciones.
Ejecutar: pytest tests/
"""
import pytest
from unittest.mock import patch, MagicMock

CASOS = [
    ("Tengo que entregar el informe el viernes", "TAREA"),
    ("Gasté 15000 en el almuerzo",               "GASTO"),
    ("Me pagaron 500000 de freelance",            "INGRESO"),
    ("Apunta que React usa virtual DOM",          "NOTA"),
    ("https://docs.python.org",                   "LINK"),
    ("Cuánto llevo gastado esta semana?",         "PREGUNTA"),
]

@pytest.mark.parametrize("mensaje,categoria_esperada", CASOS)
def test_clasificacion(mensaje, categoria_esperada):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "content": [{"text": f'{{"categoria":"{categoria_esperada}","confianza":0.95}}'}]
    }
    mock_resp.raise_for_status = MagicMock()

    with patch("src.models.llm.requests.post", return_value=mock_resp):
        from src.models.llm import clasificar_mensaje
        resultado = clasificar_mensaje(mensaje)
        assert resultado["categoria"] == categoria_esperada
EOF
echo "✅ tests/test_clasificador.py"

# ─── docs/ ────────────────────────────────────────────────────
mkdir -p docs/demo_screenshots
cat > docs/README.md << 'EOF'
# Documentación GestorIA

## Contenido
- `arquitectura.png`     — diagrama del sistema (exportar del README o Excalidraw)
- `demo_screenshots/`    — capturas del bot en Telegram y el dashboard Streamlit

## Pasos para generar evidencia
1. Envía 10+ mensajes distintos al bot
2. Verifica que aparecen en Google Sheets
3. Abre el dashboard y toma capturas de cada vista
4. Exporta los flujos de n8n como .json y reemplaza los placeholders en n8n_workflows/
EOF
echo "✅ docs/"

# ─── data/.gitkeep ────────────────────────────────────────────
touch data/raw/.gitkeep
touch data/processed/.gitkeep
echo "✅ data/ .gitkeep"

# ─── README.md ────────────────────────────────────────────────
cat > README.md << 'EOF'
# GestorIA 🧠
**Asistente Personal Inteligente para Estudiantes y Emprendedores**

Sistema de gestión de información personal que captura mensajes en lenguaje natural
vía Telegram, los clasifica con IA y los visualiza en un dashboard interactivo.

## Stack
| Capa | Tecnología |
|------|------------|
| Interfaz | Telegram Bot API |
| Automatización | n8n (self-hosted) |
| IA | Claude API (Anthropic) |
| Almacenamiento | Google Sheets |
| Dashboard | Streamlit |

## Instalación rápida
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # completa con tus claves
```

## Levantar el dashboard
```bash
streamlit run src/dashboard/app.py
```

## Correr pruebas
```bash
pytest tests/
```

## Importar flujos n8n
Ver `n8n_workflows/README.md`
EOF
echo "✅ README.md actualizado"

echo ""
echo "─────────────────────────────────────────"
echo "✅ Setup completo. Estructura final:"
find . -not -path './venv/*' -not -path './.git/*' -not -path './__pycache__/*' | sort
