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
