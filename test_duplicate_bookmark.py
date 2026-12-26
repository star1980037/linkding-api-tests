import requests

BASE_URL = "http://localhost:9090"


def test_create_with_existing_url_updates_existing_bookmark(bookmark, auth_headers):
    count_before = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        timeout=10,
    ).json()["count"]

    new_title = bookmark["title"] + "-duplicate"
    new_description = "updated by duplicate url test"

    response = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        json={
            "url": bookmark["url"],
            "title": new_title,
            "description": new_description,
        },
        params={"disable_scraping": "true"},
        timeout=10,
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"] == bookmark["id"]
    assert body["title"] == new_title
    assert body["description"] == new_description
    assert body["date_added"] == bookmark["date_added"]

    count_after = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        timeout=10,
    ).json()["count"]
    assert count_after == count_before

    check = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert check.status_code == 200, check.text
    assert check.json()["title"] == new_title
