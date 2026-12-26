import uuid

import requests

BASE_URL = "http://localhost:9090"


def test_new_bookmark_defaults(bookmark):
    assert bookmark["is_archived"] is False
    assert bookmark["unread"] is False
    assert bookmark["shared"] is False
    assert bookmark["notes"] == ""
    assert bookmark["tag_names"] == []


def test_create_bookmark_with_all_editable_fields(bookmark_factory, auth_headers):
    created = bookmark_factory(
        description="custom description",
        notes="notes for automated test",
        unread=True,
        shared=True,
        is_archived=True,
    )

    assert created["description"] == "custom description"
    assert created["notes"] == "notes for automated test"
    assert created["unread"] is True
    assert created["shared"] is True
    assert created["is_archived"] is True

    fetched = requests.get(
        f"{BASE_URL}/api/bookmarks/{created['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["notes"] == "notes for automated test"
    assert body["unread"] is True
    assert body["shared"] is True
    assert body["is_archived"] is True


def test_put_bookmark_updates_fields(bookmark, auth_headers):
    payload = {
        "url": bookmark["url"],
        "title": "put-title-" + uuid.uuid4().hex[:8],
        "description": "put description",
        "notes": "put notes",
    }

    response = requests.put(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        json=payload,
        timeout=10,
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["description"] == payload["description"]
    assert body["notes"] == payload["notes"]

    fetched = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["title"] == payload["title"]
    assert fetched.json()["notes"] == payload["notes"]


def test_put_without_url_returns_400_and_keeps_original(bookmark, auth_headers):
    response = requests.put(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        json={"title": "no url"},
        timeout=10,
    )
    assert response.status_code == 400, response.text

    fetched = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert fetched.status_code == 200, fetched.text
    assert fetched.json()["title"] == bookmark["title"]


def test_patch_multiple_fields_keeps_other_fields(bookmark, auth_headers):
    response = requests.patch(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        json={"notes": "patched notes", "unread": True},
        timeout=10,
    )
    assert response.status_code == 200, response.text

    fetched = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        timeout=10,
    )
    assert fetched.status_code == 200, fetched.text
    body = fetched.json()
    assert body["notes"] == "patched notes"
    assert body["unread"] is True
    assert body["title"] == bookmark["title"]
    assert body["description"] == bookmark["description"]
    assert body["url"] == bookmark["url"]
