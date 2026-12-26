import os
import uuid

import pytest
import requests

BASE_URL = "http://localhost:9090"


@pytest.fixture(scope="session")
def auth_headers():
    """登录后的请求头，包含 API Token。整个测试过程只创建一次。"""
    token = os.environ["LINKING_TOKEN"]
    return {"Authorization": f"Token {token}"}


@pytest.fixture
def bookmark_factory(auth_headers):
    """返回一个“造书签”的函数；测试结束后自动删除它造出来的所有书签。"""
    created_ids = []

    def create(**overrides):
        unique = uuid.uuid4().hex[:12]
        payload = {
            "url": f"https://example.com/factory-{unique}",
            "title": f"factory-test-{unique}",
            "description": "bookmark created by pytest factory",
        }
        payload.update(overrides)

        response = requests.post(
            f"{BASE_URL}/api/bookmarks/",
            headers=auth_headers,
            json=payload,
            params={"disable_scraping": "true"},
            timeout=10,
        )
        assert response.status_code == 201, response.text
        data = response.json()
        created_ids.append(data["id"])
        return data

    yield create

    for bookmark_id in created_ids:
        delete_response = requests.delete(
            f"{BASE_URL}/api/bookmarks/{bookmark_id}/",
            headers=auth_headers,
            timeout=10,
        )
        assert delete_response.status_code == 204, delete_response.text


@pytest.fixture
def bookmark(bookmark_factory):
    """每条用例开始前创建一个新书签，用例结束后自动删除。"""
    return bookmark_factory()
