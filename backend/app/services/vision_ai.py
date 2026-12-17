import json

from fastapi import HTTPException
from google import genai
from google.genai import errors, types

from app.config import settings

MODEL = "gemini-2.5-flash"

_client = genai.Client(api_key=settings.GEMINI_API_KEY)

IDENTIFY_PROMPT = """Eres un experto en cartas de Pokémon TCG.
Analiza esta imagen y devuelve un JSON con esta estructura:
{
  "name": "Nombre del Pokémon o carta tal y como aparece",
  "set_name": "Nombre del set si lo identificas, o null",
  "number": "Número de carta tal como aparece (ej: 25/102), o null",
  "rarity": "Rareza visible en la carta si la distingues, o null",
  "language": "Idioma del texto de la carta (en, es, ja, etc.)"
}
Si no puedes identificar la carta con confianza devuelve "name": null.
"""


async def identify_card(image_bytes: bytes, mime_type: str) -> dict:
    """Envía la imagen a Gemini Vision y devuelve los datos identificados."""
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

    try:
        response = await _client.aio.models.generate_content(
            model=MODEL,
            contents=[IDENTIFY_PROMPT, image_part],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0,
            ),
        )
    except errors.APIError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Error al consultar el servicio de IA: {e.message}",
        )

    text = (response.text or "").strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=422,
            detail=f"No se pudo parsear respuesta de IA: {text}",
        )

    if not isinstance(data, dict):
        raise HTTPException(
            status_code=422,
            detail=f"Respuesta de IA con formato inesperado: {text}",
        )

    return data