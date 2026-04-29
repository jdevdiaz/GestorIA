"""
Pipeline de procesamiento — versión Python del flujo n8n.
Útil para pruebas locales sin levantar n8n.
"""
from config.prompts import (PROMPT_TAREA, PROMPT_NOTA,
                             PROMPT_GASTO, PROMPT_INGRESO)
from src.models.llm import clasificar_mensaje, extraer_entidades
from src.models.sheets import insertar_registro
from src.models.tasks import crear_tarea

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
    task_id = None

    if categoria in PROMPT_MAP:
        datos = extraer_entidades(mensaje, PROMPT_MAP[categoria])
        etiquetas = datos.pop("etiquetas", [])

    if categoria == "TAREA":
        task_id = crear_tarea(
            titulo=datos.get("titulo", "Tarea sin título"),
            fecha_limite=datos.get("fecha_limite"),
            notas=datos.get("notas", ""),
        )
        if task_id:
            datos["task_id"] = task_id

    row_id = insertar_registro(categoria, mensaje, datos, etiquetas, usuario_id)

    return {
        "id": row_id,
        "categoria": categoria,
        "datos": datos,
        "task_id": task_id,
        "respuesta": (
            f"✅ {categoria} registrado (id: {row_id})"
            + (f" | task_id: {task_id}" if task_id else "")
        ),
    }
