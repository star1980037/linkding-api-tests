import os
import sqlite3
import uuid

import requests

BASE_URL = "http://localhost:9090"
DB_PATH = os.environ.get(
    "LINKDING_DB_PATH",
    r"C:\Users\lixin\Desktop\linkding-data\db.sqlite3",
)


def query_one(sql, params=()):
    connection = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        return connection.execute(sql, params).fetchone()
    finally:
        connection.close()


def test_created_bookmark_exists_in_database(bookmark):
    row = query_one(
        "SELECT title, url, is_archived FROM bookmarks_bookmark WHERE id = ?",
        (bookmark["id"],),
    )

    assert row is not None
    assert row[0] == bookmark["title"]
    assert row[1] == bookmark["url"]
    assert bool(row[2]) == bookmark["is_archived"]


def test_patch_title_updates_database(bookmark, auth_headers):
    new_title = "db-check-" + uuid.uuid4().hex[:8]

    response = requests.patch(
        f"{BASE_URL}/api/bookmarks/{bookmark['id']}/",
        headers=auth_headers,
        json={"title": new_title},
        timeout=10,
    )
    assert response.status_code == 200, response.text

    row = query_one(
        "SELECT title FROM bookmarks_bookmark WHERE id = ?",
        (bookmark["id"],),
    )
    assert row is not None
    assert row[0] == new_title
