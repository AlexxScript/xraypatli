import io

from app.main import app

client = app.test_client()


def test_health():
    assert client.get("/health").status_code == 200


def test_rechaza_archivo_invalido():
    r = client.post("/predict", data={"file": (io.BytesIO(b"hola"), "a.png")})
    assert r.status_code == 400
