from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_shorten_url():
    response = client.post("/shorten", json={"url": "https://www.example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["orginal_url"] == "https://www.example.com/"
    assert "short_code" in data
    assert len(data["short_code"]) == 6
    assert data["short_url"] == f"http://localhost:8000/{data['short_code']}"


def test_same_url_returns_same_code():
    response1 = client.post("/shorten", json={"url": "https://www.example.com"})
    response2 = client.post("/shorten", json={"url": "https://www.example.com"})
    assert response1.status_code == 200
    assert response2.status_code == 200
    assert response1.json()["short_code"] == response2.json()["short_code"]


def test_redirect():
    shorten_response = client.post("/shorten", json={"url": "https://www.example.com"})
    code = shorten_response.json()["short_code"]
    
    redirect_response = client.get(f"/{code}", follow_redirects=False)
    assert redirect_response.status_code == 307
    assert redirect_response.headers["location"] == "https://www.example.com/"


def test_invalid_code():
    response = client.get("/invalidcode")
    assert response.status_code == 404