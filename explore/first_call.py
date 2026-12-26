import os

import requests

BASE_URL = "http://localhost:9090"

# 从环境变量里读取 Token，不把 Token 写死在代码里
token = os.environ["LINKING_TOKEN"]

# 向 linkding 的“书签列表”接口发送 GET 请求
response = requests.get(
    f"{BASE_URL}/api/bookmarks/",
    headers={"Authorization": f"Token {token}"},
    timeout=10,
)

print("status:", response.status_code)
print("body:", response.json())
