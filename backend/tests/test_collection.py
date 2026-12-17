from app.services.price_aggregator import estimate_value
from tests.conftest import registrar

CARTA = {"pokemontcg_id": "base1-58", "name": "Pikachu", "set_name": "Base Set",
         "number": "58", "rarity": "Common", "quantity": 2, "condition": "near_mint"}


def test_anadir_carta_calcula_el_valor(client, auth, falsa_api_cartas):
    r = client.post("/collection", json=CARTA, headers=auth)
    assert r.status_code == 200
    data = r.json()
    assert data["card"]["name"] == "Pikachu"
    # trend 2,00 € x 0,85 (near_mint) x 2 unidades
    assert data["estimated_value"] == 3.4


def test_resumen_de_la_coleccion(client, auth, falsa_api_cartas):
    client.post("/collection", json=CARTA, headers=auth)

    r = client.get("/collection", headers=auth)
    assert r.status_code == 200
    resumen = r.json()
    assert resumen["total_cards"] == 2
    assert resumen["total_value_eur"] == 3.4
    assert resumen["by_rarity"]["Common"] == {"count": 2, "value": 3.4}


def test_borrar_carta(client, auth, falsa_api_cartas):
    creada = client.post("/collection", json=CARTA, headers=auth).json()

    r = client.delete(f"/collection/{creada['id']}", headers=auth)
    assert r.status_code == 200
    assert client.delete(f"/collection/{creada['id']}", headers=auth).status_code == 404
    assert client.get("/collection", headers=auth).json()["total_cards"] == 0


def test_cada_usuario_solo_ve_y_borra_lo_suyo(client, auth, falsa_api_cartas):
    creada = client.post("/collection", json=CARTA, headers=auth).json()
    otro = registrar(client, "bea@example.com")

    assert client.get("/collection", headers=otro).json()["total_cards"] == 0
    assert client.delete(f"/collection/{creada['id']}", headers=otro).status_code == 404
    assert client.get("/collection", headers=auth).json()["total_cards"] == 2


# --- Cálculo de valor (sin base de datos ni red) ---

def test_valor_segun_estado():
    precios = {"cardmarket": {"trend": 10.0}}
    assert estimate_value(precios, "mint") == 10.0
    assert estimate_value(precios, "near_mint") == 8.5
    assert estimate_value(precios, "poor") == 2.0


def test_valor_usa_tcgplayer_si_no_hay_cardmarket():
    precios = {"tcgplayer": {"market": 10.0}}
    assert estimate_value(precios, "mint") == 9.2  # 10 USD x 0,92


def test_valor_sin_precios():
    assert estimate_value(None) is None
    assert estimate_value({}) is None