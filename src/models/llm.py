"""
Cliente para Gemini API.
Incluye retries, timeout y limpieza de JSON de salida.
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

import google.generativeai as genai

from config.prompts import PROMPT_CLASIFICADOR
from config.settings import GEMINI_API_KEY, GEMINI_MODEL

genai.configure(api_key=GEMINI_API_KEY)
_MODEL = genai.GenerativeModel(GEMINI_MODEL)
_REQUEST_TIMEOUT_SECONDS = 10
_MAX_RETRIES = 2


def _limpiar_json_texto(texto: str) -> str:
    """Limpia bloques markdown y devuelve texto JSON."""
    limpio = texto.strip()
    if limpio.startswith("```"):
        limpio = limpio.replace("```json", "").replace("```JSON", "")
        limpio = limpio.replace("```", "").strip()
    return limpio


def _parsear_json_con_fallback(texto: str) -> dict:
    """Intenta parsear JSON. Si falla, extrae contenido entre llaves."""
    limpio = _limpiar_json_texto(texto)
    try:
        return json.loads(limpio)
    except json.JSONDecodeError:
        inicio = limpio.find("{")
        fin = limpio.rfind("}")
        if inicio != -1 and fin != -1 and fin > inicio:
            return json.loads(limpio[inicio : fin + 1])
        raise


def _generar_con_timeout(prompt: str) -> str:
    """Ejecuta la llamada a Gemini con timeout duro."""
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(_MODEL.generate_content, prompt)
        try:
            response = future.result(timeout=_REQUEST_TIMEOUT_SECONDS)
        except FuturesTimeoutError as exc:
            raise TimeoutError("Timeout al llamar Gemini") from exc
    return getattr(response, "text", "") or ""


def _invocar_gemini_json(prompt: str) -> dict:
    """Invoca Gemini con reintentos y salida JSON."""
    ultimo_error = None
    for intento in range(_MAX_RETRIES + 1):
        try:
            texto = _generar_con_timeout(prompt)
            return _parsear_json_con_fallback(texto)
        except Exception as exc:
            ultimo_error = exc
            if intento < _MAX_RETRIES:
                time.sleep(1.2 * (intento + 1))
                continue
            break
    raise RuntimeError(f"No fue posible obtener JSON válido de Gemini: {ultimo_error}")


def clasificar_mensaje(mensaje: str) -> dict:
    """Clasifica un mensaje en una categoría usando Gemini."""
    prompt = f"{PROMPT_CLASIFICADOR}\n\nMensaje: {mensaje}"
    return _invocar_gemini_json(prompt)


def extraer_entidades(mensaje: str, prompt_template: str) -> dict:
    """Extrae entidades de un mensaje usando prompt específico."""
    prompt = prompt_template.replace("{mensaje}", mensaje)
    return _invocar_gemini_json(prompt)
