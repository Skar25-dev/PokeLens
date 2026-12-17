from app.services import pokemontcg, vision_ai

FOTO = {"file": ("carta.jpg", b"bytes-de-una-foto", "image/jpeg")}


def test_escaneo_correcto(client, falsa_ia, falsa_api_cartas):
    r = client.post("/scan", files=FOTO)
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Pikachu"
    assert data["pokemontcg_id"] == "base1-58"
    assert data["prices"]["cardmarket"]["trend"] == 2.0


def test_rechaza_archivos_que_no_son_imagen(client, falsa_ia):
    r = client.post("/scan", files={"file": ("nota.txt", b"hola", "text/plain")})
    assert r.status_code == 400
    assert "imagen" in r.json()["detail"]


def test_carta_no_identificada(client, monkeypatch):
    async def no_identifica(image_bytes, mime_type):
        return {"name": None}
    monkeypatch.setattr(vision_ai, "identify_card", no_identifica)

    r = client.post("/scan", files=FOTO)
    assert r.status_code == 404


def test_sin_precio_devuelve_lo_identificado(client, falsa_ia, monkeypatch):
    async def sin_resultados(name, number=None, set_name=None):
        return None
    monkeypatch.setattr(pokemontcg, "search_card", sin_resultados)

    r = client.post("/scan", files=FOTO)
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Pikachu"
    assert data["prices"] is None