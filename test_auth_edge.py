import pytest
import requests

BASE_URL = "http://localhost:9090"


@pytest.mark.parametrize(
    "authorization",
    [
        pytest.param("Token not-a-real-token", id="invalid_token"),
        pytest.param("Bearer not-a-real-token", id="wrong_scheme"),
    ],
)
def test_list_bookmarks_rejects_invalid_auth(authorization):
    response = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers={"Authorization": authorization},
        timeout=10,
    )

    assert response.status_code == 401, response.text


def test_create_bookmark_without_token_returns_401():
    response = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        json={"url": "https://example.com/should-not-be-created"},
        params={"disable_scraping": "true"},
        timeout=10,
    )

    assert response.status_code == 401, response.text
