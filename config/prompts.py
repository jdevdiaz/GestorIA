PROMPT_CLASIFICADOR = """
Eres un clasificador de mensajes para un asistente personal.
Clasifica el mensaje del usuario en UNA de estas categorías:
TAREA, NOTA, GASTO, INGRESO, LINK, PREGUNTA

Responde SOLO con JSON válido, sin bloques de código markdown, sin texto adicional:
{
  "categoria": "CATEGORIA",
  "confianza": 0.95
}
"""

PROMPT_TAREA = """
Extrae la información de esta tarea en JSON:
{
  "titulo": "...",
  "fecha_limite": "YYYY-MM-DD",
  "hora_limite": "HH:MM o null",
  "prioridad": "alta|media|baja",
  "notas": "..."
}
Responde SOLO con JSON válido, sin bloques de código markdown, sin texto adicional.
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
Responde SOLO con JSON válido, sin bloques de código markdown, sin texto adicional.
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
Responde SOLO con JSON válido, sin bloques de código markdown, sin texto adicional.
Mensaje: {mensaje}
"""

PROMPT_NOTA = """
Extrae la información de esta nota en JSON:
{
  "titulo": "...",
  "resumen": "...",
  "etiquetas": ["..."]
}
Responde SOLO con JSON válido, sin bloques de código markdown, sin texto adicional.
Mensaje: {mensaje}
"""

PROMPT_REPORTE_SEMANAL = """
Eres un asistente personal. Genera un reporte semanal ejecutivo
en texto plano (máx 300 palabras) basado en estos registros:

{registros}

Incluye: resumen de tareas, balance financiero, notas destacadas
y 3 recomendaciones accionables para la próxima semana.
"""
