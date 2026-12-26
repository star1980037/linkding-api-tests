import os
import uuid

import requests

BASE_URL = "http://localhost:9090"
TOKEN = os.environ["LINKING_TOKEN"]
HEADERS = {"Authorization": f"Token {TOKEN}"}

unique = uuid.uuid4().hex[:12]
created = requests.post(
    f"{BASE_URL}/api/bookmarks/",
    headers=HEADERS,
    json={
        "url": f"https://example.com/assets-{unique}",
        "title": f"assets-{unique}",
    },
    params={"disable_scraping": "true"},
    timeout=10,
)
print("create bookmark:", created.status_code)
bookmark_id = created.json()["id"]
assets_url = f"{BASE_URL}/api/bookmarks/{bookmark_id}/assets/"

try:
    before = requests.get(assets_url, headers=HEADERS, timeout=10)
    print("list before:", before.status_code, before.text)

    upload = requests.post(
        f"{assets_url}upload/",
        headers=HEADERS,
        files={"file": ("note.txt", b"hello linkding asset", "text/plain")},
        timeout=10,
    )
    print("upload:", upload.status_code, upload.text)

    if upload.status_code in (200, 201):
        asset_id = upload.json()["id"]
        listing = requests.get(assets_url, headers=HEADERS, timeout=10)
        print("list after upload:", listing.status_code, listing.text)

        detail = requests.get(f"{assets_url}{asset_id}/", headers=HEADERS, timeout=10)
        print("asset detail:", detail.status_code, detail.text)

        download = requests.get(
            f"{assets_url}{asset_id}/download/",
            headers=HEADERS,
            timeout=10,
        )
        print("download:", download.status_code, repr(download.content[:100]))

        delete = requests.delete(
            f"{assets_url}{asset_id}/",
            headers=HEADERS,
            timeout=10,
        )
        print("delete asset:", delete.status_code)

        after = requests.get(assets_url, headers=HEADERS, timeout=10)
        print("list after delete:", after.status_code, after.text)
finally:
    deleted = requests.delete(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=HEADERS,
        timeout=10,
    )
    print("delete bookmark:", deleted.status_code)
