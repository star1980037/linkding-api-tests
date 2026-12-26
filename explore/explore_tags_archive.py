import os
import uuid

import requests

BASE_URL = "http://localhost:9090"
TOKEN = os.environ["LINKING_TOKEN"]
HEADERS = {"Authorization": f"Token {TOKEN}"}

unique = uuid.uuid4().hex[:12]
tag_name = f"tag-{unique}"
url = f"https://example.com/archive-{unique}"

created = requests.post(
    f"{BASE_URL}/api/bookmarks/",
    headers=HEADERS,
    json={
        "url": url,
        "title": f"archive-{unique}",
        "tag_names": [tag_name],
    },
    params={"disable_scraping": "true"},
    timeout=10,
)
print("create:", created.status_code, created.text)

bookmark_id = created.json()["id"]

try:
    tags_response = requests.get(f"{BASE_URL}/api/tags/", headers=HEADERS, timeout=10)
    matches = [t for t in tags_response.json()["results"] if t["name"] == tag_name]
    print("tag list status:", tags_response.status_code)
    print("matching tag:", matches)

    archive = requests.post(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/archive/",
        headers=HEADERS,
        timeout=10,
    )
    print("archive:", archive.status_code, archive.text[:300])

    after_archive = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=HEADERS,
        timeout=10,
    )
    print("after archive: is_archived =", after_archive.json().get("is_archived"))

    archived_list = requests.get(
        f"{BASE_URL}/api/bookmarks/archived/",
        params={"limit": 100},
        headers=HEADERS,
        timeout=10,
    )
    archived_ids = [item["id"] for item in archived_list.json().get("results", [])]
    print("archived list status:", archived_list.status_code, "contains bookmark:", bookmark_id in archived_ids)

    unarchive = requests.post(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/unarchive/",
        headers=HEADERS,
        timeout=10,
    )
    print("unarchive:", unarchive.status_code, unarchive.text[:300])

    after_unarchive = requests.get(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=HEADERS,
        timeout=10,
    )
    print("after unarchive: is_archived =", after_unarchive.json().get("is_archived"))
finally:
    deleted = requests.delete(
        f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
        headers=HEADERS,
        timeout=10,
    )
    print("delete bookmark:", deleted.status_code)

    tags_response = requests.get(f"{BASE_URL}/api/tags/", headers=HEADERS, timeout=10)
    for t in tags_response.json().get("results", []):
        if t["name"] == tag_name:
            remove_tag = requests.delete(
                f"{BASE_URL}/api/tags/{t['id']}/",
                headers=HEADERS,
                timeout=10,
            )
            print("delete tag:", remove_tag.status_code)
