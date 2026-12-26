import requests

BASE_URL = "http://localhost:9090"


def test_list_bookmarks_without_token_returns_401():
    response = requests.get(f"{BASE_URL}/api/bookmarks/", timeout=10)

    assert response.status_code == 401


def test_list_bookmarks_with_token_returns_200(auth_headers):
    response = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        timeout=10,
    )

    assert response.status_code == 200
    body = response.json()
    assert "count" in body
    assert "results" in body
    assert isinstance(body["count"], int)
    assert isinstance(body["results"], list)
