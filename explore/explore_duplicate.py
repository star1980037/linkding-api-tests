import os
import uuid

import requests

BASE_URL = "http://localhost:9090"
TOKEN = os.environ["LINKING_TOKEN"]
HEADERS = {"Authorization": f"Token {TOKEN}"}

unique = uuid.uuid4().hex[:12]
url = f"https://example.com/duplicate-{unique}"


def get_count():
    response = requests.get(f"{BASE_URL}/api/bookmarks/", headers=HEADERS, timeout=10)
    return response.json().get("count")


print("count before:", get_count())

first = requests.post(
    f"{BASE_URL}/api/bookmarks/",
    headers=HEADERS,
    json={"url": url, "title": f"first-{unique}", "description": "first"},
    params={"disable_scraping": "true"},
    timeout=10,
)
print("first status:", first.status_code)
print("first body:", first.text)

ids = set()
if first.status_code == 201:
    ids.add(first.json()["id"])

try:
    second = requests.post(
        f"{BASE_URL}/api/bookmarks/",
        headers=HEADERS,
        json={"url": url, "title": f"second-{unique}", "description": "second"},
        params={"disable_scraping": "true"},
        timeout=10,
    )
    print("second status:", second.status_code)
    print("second body:", second.text)

    if second.status_code in (200, 201):
        ids.add(second.json()["id"])

    print("count after duplicate:", get_count())

    if first.status_code == 201:
        original = requests.get(
            f"{BASE_URL}/api/bookmarks/{first.json()['id']}/",
            headers=HEADERS,
            timeout=10,
        )
        print("original after duplicate:", original.status_code, original.text)
finally:
    for bookmark_id in ids:
        deleted = requests.delete(
            f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
            headers=HEADERS,
            timeout=10,
        )
        print("cleanup", bookmark_id, deleted.status_code)
