import pytest
import requests

BASE_URL = "http://localhost:9090"


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"title": "missing url"}, id="missing_url"),
        pytest.param({"url": "not-a-url", "title": "invalid url"}, id="invalid_url"),
        pytest.param({"url": "", "title": "empty url"}, id="empty_url"),
    ],
)
def test_create_bookmark_rejects_invalid_payload(payload, auth_headers):
    response = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        json=payload,
        params={"disable_scraping": "true"},
        timeout=10,
    )

    assert response.status_code == 400, response.text
