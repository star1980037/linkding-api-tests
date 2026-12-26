import requests

BASE_URL = "http://localhost:9090"


def test_archive_and_unarchive_bookmark(bookmark, auth_headers):
    bookmark_id = bookmark["id"]

    archive = requests.post(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/archive/",
        headers=auth_headers,
        timeout=10,
    )
    assert archive.status_code == 204, archive.text

    after_archive = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert after_archive.status_code == 200, after_archive.text
    assert after_archive.json()["is_archived"] is True

    archived_list = requests.get(
        f"{BASE_URL}/api/bookmarks/archived/",
        headers=auth_headers,
        params={"limit": 100},
        timeout=10,
    )
    assert archived_list.status_code == 200, archived_list.text
    archived_ids = [item["id"] for item in archived_list.json()["results"]]
    assert bookmark_id in archived_ids

    unarchive = requests.post(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/unarchive/",
        headers=auth_headers,
        timeout=10,
    )
    assert unarchive.status_code == 204, unarchive.text

    after_unarchive = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert after_unarchive.status_code == 200, after_unarchive.text
    assert after_unarchive.json()["is_archived"] is False

    archived_after = requests.get(
        f"{BASE_URL}/api/bookmarks/archived/",
        headers=auth_headers,
        params={"limit": 100},
        timeout=10,
    )
    assert archived_after.status_code == 200, archived_after.text
    remaining_ids = [item["id"] for item in archived_after.json()["results"]]
    assert bookmark_id not in remaining_ids
