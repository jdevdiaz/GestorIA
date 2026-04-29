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
