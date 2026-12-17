"""Pruebas de vision_ai con un cliente de Gemini simulado (sin red ni clave real)."""
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from google.genai import errors

from app.services import vision_ai


def cliente_falso(texto=None, error=None):
    """Imita client.aio.models.generate_content."""
    llamadas = []

    async def generate_content(**kwargs):
        llamadas.append(kwargs)
        if error:
            raise error
        return SimpleNamespace(text=texto)

    cliente = SimpleNamespace(
        aio=SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    )
    return cliente, llamadas


def identificar():
    return asyncio.run(vision_ai.identify_card(b"foto", "image/jpeg"))


def test_respuesta_correcta(monkeypatch):
    cliente, llamadas = cliente_falso('{"name": "Pikachu", "number": "25/102"}')
    monkeypatch.setattr(vision_ai, "_client", cliente)

    assert identificar()["name"] == "Pikachu"
    # Se pide JSON a Gemini y sin aleatoriedad
    config = llamadas[0]["config"]
    assert config.response_mime_type == "application/json"
    assert config.temperature == 0


def test_json_invalido(monkeypatch):
    cliente, _ = cliente_falso("esto no es json")
    monkeypatch.setattr(vision_ai, "_client", cliente)

    with pytest.raises(HTTPException) as e:
        identificar()
    assert e.value.status_code == 422


def test_respuesta_vacia(monkeypatch):
    cliente, _ = cliente_falso(None)
    monkeypatch.setattr(vision_ai, "_client", cliente)

    with pytest.raises(HTTPException) as e:
        identificar()
    assert e.value.status_code == 422


def test_json_que_no_es_un_objeto(monkeypatch):
    cliente, _ = cliente_falso("[1, 2, 3]")
    monkeypatch.setattr(vision_ai, "_client", cliente)

    with pytest.raises(HTTPException) as e:
        identificar()
    assert e.value.status_code == 422


def test_error_de_la_api_de_gemini(monkeypatch):
    error = errors.APIError(429, {"error": {"message": "cuota agotada", "status": "RESOURCE_EXHAUSTED"}})
    cliente, _ = cliente_falso(error=error)
    monkeypatch.setattr(vision_ai, "_client", cliente)

    with pytest.raises(HTTPException) as e:
        identificar()
    assert e.value.status_code == 502
    assert "cuota agotada" in e.value.detail