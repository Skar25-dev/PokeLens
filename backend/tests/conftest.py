import os
import tempfile

# Las variables de entorno deben fijarse ANTES de importar la app:
# la configuración y el motor de base de datos se crean al importar.
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["SECRET_KEY"] = "clave-solo-para-tests"
os.environ["GEMINI_API_KEY"] = "clave-falsa"
os.environ["POKEMONTCG_API_KEY"] = ""

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app
from app.services import pokemontcg, vision_ai


@pytest.fixture(autouse=True)
def base_de_datos_limpia():
    """Cada test empieza con las tablas vacías."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


def registrar(client, email="ana@example.com", password="secreta123"):
    """Registra un usuario y devuelve las cabeceras con su token."""
    r = client.post("/auth/register", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def auth(client):
    return registrar(client)


@pytest.fixture
def falsa_ia(monkeypatch):
    """Sustituye a Gemini: devuelve una carta fija sin llamar a Internet."""
    async def identificar(image_bytes, mime_type):
        return {"name": "Pikachu", "set_name": "Base Set", "number": "58/102",
                "rarity": "Common", "language": "en"}
    monkeypatch.setattr(vision_ai, "identify_card", identificar)


@pytest.fixture
def falsa_api_cartas(monkeypatch):
    """Sustituye a la PokéTCG API: devuelve una carta con precios fijos."""
    carta = {
        "name": "Pikachu", "set_name": "Base Set", "number": "58",
        "rarity": "Common", "image_url": "https://example.com/pikachu.png",
        "pokemontcg_id": "base1-58",
        "prices": {"cardmarket": {"low": 1.0, "trend": 2.0, "avg30": 1.8, "currency": "EUR"}},
    }

    async def buscar(name, number=None, set_name=None):
        return carta

    async def por_id(pokemontcg_id):
        return carta

    monkeypatch.setattr(pokemontcg, "search_card", buscar)
    monkeypatch.setattr(pokemontcg, "get_card_by_id", por_id)
    return carta