import requests

BASE_URL = "http://localhost:9090"


def test_get_bookmark_by_id(bookmark, auth_headers):
    response = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["id"] == bookmark["id"]
    assert body["title"] == bookmark["title"]
    assert body["url"] == bookmark["url"]
    assert body["description"] == bookmark["description"]


def test_patch_bookmark_title(bookmark, auth_headers):
    new_title = bookmark["title"] + "-updated"
    response = requests.patch(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        json={"title": new_title},
        timeout=10,
    )

    assert response.status_code == 200, response.text
    assert response.json()["title"] == new_title

    check = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert check.status_code == 200, check.text
    body = check.json()
    assert body["title"] == new_title
    assert body["description"] == bookmark["description"]
    assert body["url"] == bookmark["url"]
