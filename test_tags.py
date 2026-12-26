import uuid

import requests

BASE_URL = "http://localhost:9090"


def test_create_bookmark_with_tag_creates_tag(auth_headers):
    unique = uuid.uuid4().hex[:12]
    tag_name = f"tag-{unique}"

    response = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        json={
            "url": f"https://example.com/tag-test-{unique}",
            "title": f"tag-test-{unique}",
            "tag_names": [tag_name],
        },
        params={"disable_scraping": "true"},
        timeout=10,
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert tag_name in body["tag_names"]
    bookmark_id = body["id"]
    tag_id = None

    try:
        tags_response = requests.get(
            f"{BASE_URL}/api/tags/",
            headers=auth_headers,
            timeout=10,
        )
        assert tags_response.status_code == 200, tags_response.text

        matches = [
            tag for tag in tags_response.json()["results"]
            if tag["name"] == tag_name
        ]
        assert len(matches) == 1
        tag_id = matches[0]["id"]
    finally:
        deleted_bookmark = requests.delete(
            f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert deleted_bookmark.status_code == 204, deleted_bookmark.text

        if tag_id is not None:
            deleted_tag = requests.delete(
                f"{BASE_URL}/api/tags/{tag_id}/",
                headers=auth_headers,
                timeout=10,
            )
            assert deleted_tag.status_code == 204, deleted_tag.text


def test_create_retrieve_delete_tag(auth_headers):
    tag_name = f"tag-{uuid.uuid4().hex[:12]}"
    created = requests.post(
        f"{BASE_URL}/api/tags/",
        headers=auth_headers,
        json={"name": tag_name},
        timeout=10,
    )
    assert created.status_code == 201, created.text
    tag_id = created.json()["id"]

    try:
        fetched = requests.get(
            f"{BASE_URL}/api/tags/{tag_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert fetched.status_code == 200, fetched.text
        assert fetched.json()["name"] == tag_name
    finally:
        deleted = requests.delete(
            f"{BASE_URL}/api/tags/{tag_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert deleted.status_code == 204, deleted.text

    after_delete = requests.get(
        f"{BASE_URL}/api/tags/{tag_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert after_delete.status_code == 404
