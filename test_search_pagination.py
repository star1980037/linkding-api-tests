import uuid

import requests

BASE_URL = "http://localhost:9090"


def test_search_by_title_finds_bookmark(bookmark, auth_headers):
    unique_term = bookmark["title"].split("-")[-1]

    response = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        params={"q": unique_term},
        timeout=10,
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["count"] >= 1
    assert any(item["id"] == bookmark["id"] for item in body["results"])


def test_search_no_match_returns_empty(auth_headers):
    term = "zzz" + uuid.uuid4().hex

    response = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        params={"q": term},
        timeout=10,
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["count"] == 0
    assert body["results"] == []


def test_pagination_limit_and_offset(bookmark_factory, auth_headers):
    marker = uuid.uuid4().hex[:10]
    created = [
        bookmark_factory(title=f"pg-{marker}-{i}")
        for i in range(3)
    ]

    first_page = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        params={"q": marker, "limit": 2, "offset": 0},
        timeout=10,
    )
    assert first_page.status_code == 200, first_page.text
    first_body = first_page.json()
    assert first_body["count"] == 3
    assert len(first_body["results"]) == 2
    assert first_body["next"] is not None

    second_page = requests.get(
        f"{BASE_URL}/api/bookmarks/",
        headers=auth_headers,
        params={"q": marker, "limit": 2, "offset": 2},
        timeout=10,
    )
    assert second_page.status_code == 200, second_page.text
    second_body = second_page.json()
    assert second_body["count"] == 3
    assert len(second_body["results"]) == 1
    assert second_body["next"] is None

    returned_ids = {item["id"] for item in first_body["results"]}
    returned_ids.update(item["id"] for item in second_body["results"])
    assert returned_ids == {item["id"] for item in created}
