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
