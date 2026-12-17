from tests.conftest import registrar


def test_registro_y_perfil(client):
    headers = registrar(client, "ana@example.com")
    r = client.get("/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == "ana@example.com"


def test_no_permite_email_duplicado(client):
    registrar(client, "ana@example.com")
    r = client.post("/auth/register", json={"email": "ana@example.com", "password": "otra12345"})
    assert r.status_code == 400


def test_login_correcto_e_incorrecto(client):
    registrar(client, "ana@example.com", "secreta123")

    ok = client.post("/auth/login", json={"email": "ana@example.com", "password": "secreta123"})
    assert ok.status_code == 200
    assert ok.json()["token_type"] == "bearer"

    mal = client.post("/auth/login", json={"email": "ana@example.com", "password": "incorrecta"})
    assert mal.status_code == 401


def test_rutas_protegidas_sin_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/collection").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer token-falso"}).status_code == 401