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
