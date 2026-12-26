import pytest
import requests

BASE_URL = "http://localhost:9090"
NOT_FOUND_ID = 999999999


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_missing_bookmark_returns_404(method, auth_headers):
    kwargs = {}
    if method == "PATCH":
        kwargs["json"] = {"title": "x"}

    response = requests.request(
        method,
        f"{BASE_URL}/api/bookmarks/{NOT_FOUND_ID}/",
        headers=auth_headers,
        timeout=10,
        **kwargs,
    )

    assert response.status_code == 404, response.text
