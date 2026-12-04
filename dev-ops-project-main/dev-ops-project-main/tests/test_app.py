import re


def create_short_code(client):
    response = client.post("/", data={
        "mode": "shorten",
        "url": "https://www.dcu.ie"
    })
    assert response.status_code == 200
    match = re.search(
        rb"https?://[^/]+/([a-zA-Z0-9]{8})",
        response.data
    )
    assert match is not None
    return match.group(1).decode()


def test_homepage_loads(client):
    assert client.get("/").status_code == 200


def test_create_short_url(client):
    code = create_short_code(client)
    assert len(code) == 8


def test_create_invalid_url_returns_400(client):
    response = client.post("/", data={
        "mode": "shorten",
        "url": "not-a-valid-url"
    })
    assert response.status_code == 400
    assert b"Invalid url" in response.data


def test_redirect_works(client):
    code = create_short_code(client)
    response = client.get(f"/{code}")
    assert response.status_code == 302
    assert response.location == "https://www.dcu.ie"


def test_unknown_code_returns_404(client):
    assert client.get("/thiscodedoesnotexist").status_code == 404


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "database": "ok"
    }
