# GestorIA 🧠
**Asistente Personal Inteligente para Estudiantes y Emprendedores**

Sistema de gestión de información personal que captura mensajes en lenguaje natural
vía Telegram, los clasifica con IA y los visualiza en un dashboard interactivo.

## Stack
| Capa | Tecnología |
|------|------------|
| Interfaz | Telegram Bot API |
| Automatización | n8n (self-hosted) |
| IA | Gemini 1.5 Flash (Google Generative AI) |
| Almacenamiento | Google Sheets |
| Tareas | Google Tasks |
| Dashboard | Streamlit |

## Flujo de notificaciones de tareas
1. Usuario envía una tarea por Telegram.
2. Gemini extrae `titulo`, `fecha_limite` y `hora_limite`.
3. El registro se guarda en Google Sheets.
4. Se crea la tarea en Google Tasks con fecha de vencimiento.
5. Cada 30 minutos el sistema ejecuta `verificar_y_notificar()`.
6. Si hay tareas que vencen en las próximas 2 horas, se envía alerta por Telegram.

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
