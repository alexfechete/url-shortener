import re
import pytest

URL = "https://www.dcu.ie"
INVALID_URL = "Invalid url, it should start with http:// or https://"
NOT_FOUND = "Short URL not found"


def create_url(client, url=URL, code=None):
    payload = {"url": url}
    if code is not None:
        payload["code"] = code
    return client.post("/api/shorten", json=payload)


# URL shortening
def test_shorten_generates_code(client):
    response = create_url(client)
    data = response.get_json()
    assert response.status_code == 201
    assert re.fullmatch(r"[a-zA-Z0-9]{8}", data["code"])
    assert data["long_url"] == URL
    assert data["short_url"].endswith("/" + data["code"])


def test_shorten_custom_code(client):
    response = create_url(client, code="MyCustom123")
    data = response.get_json()
    assert response.status_code == 201
    assert data["code"] == "MyCustom123"
    assert data["long_url"] == URL
    assert data["short_url"].endswith("/MyCustom123")


def test_shorten_duplicate_code(client):
    assert create_url(client, code="DCU123").status_code == 201
    response = create_url(client, "https://example.com", "DCU123")
    assert response.status_code == 409
    assert response.get_json()["error"] == "Code already taken"


@pytest.mark.parametrize("code", [
    "invalid-code", "contains space", "a" * 33
])
def test_shorten_invalid_custom_code(client, code):
    response = create_url(client, code=code)
    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Invalid code: use letters/numbers only, max 32 chars, not a reserved word"
    )


@pytest.mark.parametrize("url", [
    "not-a-url", "ftp://example.com", ""
])
def test_shorten_invalid_url(client, url):
    response = create_url(client, url=url)
    assert response.status_code == 400
    assert response.get_json()["error"] == INVALID_URL


# URL resolution
def test_resolve_code(client):
    assert create_url(client, code="Resolve123").status_code == 201
    response = client.post("/api/resolve", json={"url": "Resolve123"})
    assert response.status_code == 200
    assert response.get_json()["long_url"] == URL


def test_resolve_full_short_url(client):
    created = create_url(client, code="FullURL123")
    assert created.status_code == 201
    short_url = created.get_json()["short_url"]
    response = client.post("/api/resolve", json={"url": short_url})
    assert response.status_code == 200
    assert response.get_json()["long_url"] == URL


def test_resolve_unknown_code(client):
    response = client.post("/api/resolve", json={"url": "missing123"})
    assert response.status_code == 404
    assert response.get_json()["error"] == NOT_FOUND


# URL listing and pagination
def test_list_urls(client):
    assert create_url(client, code="First123").status_code == 201
    assert create_url(client, code="Second123").status_code == 201
    response = client.get("/api/urls")
    codes = {item["code"] for item in response.get_json()}
    assert response.status_code == 200
    assert codes == {"First123", "Second123"}


def test_list_urls_pagination(client):
    for i in range(5):
        assert create_url(client, code=f"Code{i}").status_code == 201
    first = client.get("/api/urls?limit=2&offset=0")
    second = client.get("/api/urls?limit=2&offset=2")
    assert first.status_code == 200
    assert second.status_code == 200
    first_codes = {item["code"] for item in first.get_json()}
    second_codes = {item["code"] for item in second.get_json()}
    assert len(first_codes) == len(second_codes) == 2
    assert first_codes.isdisjoint(second_codes)


def test_list_urls_max_limit(client):
    for i in range(105):
        assert create_url(client, code=f"Code{i}").status_code == 201
    response = client.get("/api/urls?limit=200")
    assert response.status_code == 200
    assert len(response.get_json()) == 100


# Individual URL details
def test_get_url_details(client):
    assert create_url(client, code="Details123").status_code == 201
    response = client.get("/api/urls/Details123")
    assert response.status_code == 200
    assert response.get_json() == {
        "code": "Details123", "long_url": URL, "hits": 0
    }


def test_get_unknown_url_details(client):
    response = client.get("/api/urls/unknown123")
    assert response.status_code == 404
    assert response.get_json()["error"] == NOT_FOUND


# Updating URLs
def test_update_url(client):
    assert create_url(client, code="Update123").status_code == 201
    response = client.put(
        "/api/urls/Update123",
        json={"url": "https://example.com"}
    )
    assert response.status_code == 200
    assert response.get_json() == {
        "code": "Update123", "long_url": "https://example.com"
    }
    details = client.get("/api/urls/Update123")
    assert details.get_json()["long_url"] == "https://example.com"


def test_update_invalid_url(client):
    assert create_url(client, code="Update123").status_code == 201
    response = client.put(
        "/api/urls/Update123",
        json={"url": "invalid-url"}
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == INVALID_URL
    details = client.get("/api/urls/Update123")
    assert details.get_json()["long_url"] == URL


def test_update_unknown_code(client):
    response = client.put(
        "/api/urls/unknown123",
        json={"url": "https://example.com"}
    )
    assert response.status_code == 404
    assert response.get_json()["error"] == NOT_FOUND


# Deleting URLs
def test_delete_url(client):
    assert create_url(client, code="Delete123").status_code == 201
    response = client.delete("/api/urls/Delete123")
    assert response.status_code == 204
    assert client.get("/api/urls/Delete123").status_code == 404
    assert client.get("/Delete123").status_code == 404


def test_delete_unknown_code(client):
    response = client.delete("/api/urls/unknown123")
    assert response.status_code == 404
    assert response.get_json()["error"] == NOT_FOUND


# Statistics and hit counts
def test_stats_empty_database(client):
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.get_json() == {
        "total_urls": 0, "total_hits": 0
    }


def test_stats_url_count(client):
    assert create_url(client, code="Stats1").status_code == 201
    assert create_url(client, code="Stats2").status_code == 201
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.get_json() == {
        "total_urls": 2, "total_hits": 0
    }


def test_stats_hit_count(client):
    assert create_url(client, code="Hits123").status_code == 201
    for _ in range(3):
        assert client.get("/Hits123").status_code == 302
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.get_json() == {
        "total_urls": 1, "total_hits": 3
    }
    details = client.get("/api/urls/Hits123")
    assert details.get_json()["hits"] == 3
