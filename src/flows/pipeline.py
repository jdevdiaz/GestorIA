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
