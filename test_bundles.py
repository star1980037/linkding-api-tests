import uuid

import requests

BASE_URL = "http://localhost:9090"


def test_bundle_crud_lifecycle(auth_headers):
    name = f"bundle-{uuid.uuid4().hex[:10]}"
    payload = {
        "name": name,
        "search": "api-test",
        "any_tags": "tag1 tag2",
        "all_tags": "",
        "excluded_tags": "ignore-me",
    }

    created = requests.post(
        f"{BASE_URL}/api/bundles/",
        headers=auth_headers,
        json=payload,
        timeout=10,
    )
    assert created.status_code == 201, created.text
    bundle = created.json()
    bundle_id = bundle["id"]
    assert bundle["name"] == name
    assert bundle["search"] == "api-test"

    try:
        listed = requests.get(
            f"{BASE_URL}/api/bundles/",
            headers=auth_headers,
            timeout=10,
        )
        assert listed.status_code == 200, listed.text
        assert any(item["id"] == bundle_id for item in listed.json()["results"])

        fetched = requests.get(
            f"{BASE_URL}/api/bundles/{bundle_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert fetched.status_code == 200, fetched.text
        assert fetched.json()["name"] == name
        assert fetched.json()["excluded_tags"] == "ignore-me"

        new_name = name + "-updated"
        updated = requests.patch(
            f"{BASE_URL}/api/bundles/{bundle_id}/",
            headers=auth_headers,
            json={"name": new_name, "search": "patched-search"},
            timeout=10,
        )
        assert updated.status_code == 200, updated.text
        assert updated.json()["name"] == new_name
        assert updated.json()["search"] == "patched-search"

        fetched_again = requests.get(
            f"{BASE_URL}/api/bundles/{bundle_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert fetched_again.status_code == 200, fetched_again.text
        assert fetched_again.json()["name"] == new_name
    finally:
        deleted = requests.delete(
            f"{BASE_URL}/api/bundles/{bundle_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert deleted.status_code == 204, deleted.text

    after_delete = requests.get(
        f"{BASE_URL}/api/bundles/{bundle_id}/",
        headers=auth_headers,
        timeout=10,
    )
    assert after_delete.status_code == 404


def test_create_bundle_without_name_returns_400(auth_headers):
    response = requests.post(
        f"{BASE_URL}/api/bundles/",
        headers=auth_headers,
        json={"search": "api-test"},
        timeout=10,
    )
    assert response.status_code == 400, response.text
