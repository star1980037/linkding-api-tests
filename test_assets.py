import requests

BASE_URL = "http://localhost:9090"


def test_asset_upload_list_download_delete(bookmark, auth_headers):
    bookmark_id = bookmark["id"]
    assets_url = f"{BASE_URL}/api/bookmarks/{bookmark_id}/assets/"
    file_content = b"hello linkding asset"

    before = requests.get(assets_url, headers=auth_headers, timeout=10)
    assert before.status_code == 200, before.text
    assert before.json()["count"] == 0
    assert before.json()["results"] == []

    upload = requests.post(
        f"{assets_url}upload/",
        headers=auth_headers,
        files={"file": ("note.txt", file_content, "text/plain")},
        timeout=10,
    )
    assert upload.status_code == 201, upload.text
    asset = upload.json()
    asset_id = asset["id"]
    assert asset["bookmark"] == bookmark_id
    assert asset["display_name"] == "note.txt"
    assert asset["content_type"] == "text/plain"
    assert asset["asset_type"] == "upload"
    assert asset["status"] == "complete"

    listing = requests.get(assets_url, headers=auth_headers, timeout=10)
    assert listing.status_code == 200, listing.text
    assert listing.json()["count"] == 1
    assert listing.json()["results"][0]["id"] == asset_id

    detail = requests.get(
        f"{assets_url}{asset_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert detail.status_code == 200, detail.text
    assert detail.json()["id"] == asset_id
    assert detail.json()["display_name"] == "note.txt"

    download = requests.get(
        f"{assets_url}{asset_id}/download/",
        headers=auth_headers,
        timeout=10,
    )
    assert download.status_code == 200, download.text
    assert download.content == file_content

    deleted = requests.delete(
        f"{assets_url}{asset_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert deleted.status_code == 204, deleted.text

    after_delete = requests.get(assets_url, headers=auth_headers, timeout=10)
    assert after_delete.status_code == 200, after_delete.text
    assert after_delete.json()["count"] == 0
    assert after_delete.json()["results"] == []
