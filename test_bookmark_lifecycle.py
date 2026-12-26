import uuid

import requests

BASE_URL = "http://localhost:9090"


def test_create_read_delete_bookmark(auth_headers):
    unique = uuid.uuid4().hex[:12]
    payload = {
        "url": f"https://example.com/linkding-test-{unique}",
        "title": f"api-test-{unique}",
        "description": "created by automated api test",
    }

    response = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        json=payload,
        params={"disable_scraping": "true"},
        timeout=10,
    )
    assert response.status_code == 201, response.text

    body = response.json()
    bookmark_id = body["id"]

    try:
        get_response = requests.get(
            f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert get_response.status_code == 200, get_response.text

        get_body = get_response.json()
        assert get_body["title"] == payload["title"]
        assert get_body["url"] == payload["url"]
    finally:
        delete_response = requests.delete(
            f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert delete_response.status_code == 204, delete_response.text

    after_delete = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert after_delete.status_code == 404
