import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
pytest.importorskip("sqlalchemy")
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_url_endpoint_and_history():
    r = client.post("/api/v1/analyze/url", json={"url": "http://example.com/login"})
    assert r.status_code == 200
    body = r.json()
    assert body["content_type"] == "url" and body["findings"] and body["recommendations"]
    history = client.get("/api/v1/analyses").json()
    assert history[0]["analysis_id"] == body["analysis_id"]
    assert "findings" not in history[0] and "metadata" not in history[0]  # não armazena conteúdo


def test_message_endpoint_validation_is_standardized():
    r = client.post("/api/v1/analyze/message", json={"text": ""})
    assert r.status_code == 422 and isinstance(r.json()["detail"], str)


def test_message_endpoint():
    r = client.post("/api/v1/analyze/message", json={"text": "Informe sua senha urgente"})
    assert r.status_code == 200 and r.json()["risk_level"] in {"moderate", "high", "critical"}


def test_qr_and_image_endpoints(make_qr):
    png = make_qr("https://bit.ly/x")
    for path in ("qr", "image"):
        r = client.post(f"/api/v1/analyze/{path}", files={"file": ("a.png", png, "image/png")})
        assert r.status_code == 200, r.text
        assert r.json()["metadata"]["decoded_content"] == "https://bit.ly/x"


def test_upload_rejections():
    r = client.post("/api/v1/analyze/qr", files={"file": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 415 and isinstance(r.json()["detail"], str)
    r = client.post("/api/v1/analyze/image", files={"file": ("a.png", b"", "image/png")})
    assert r.status_code == 400


def test_cors_preflight():
    r = client.options("/api/v1/analyze/url", headers={"Origin": "http://localhost:5173",
                                                       "Access-Control-Request-Method": "POST"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"
