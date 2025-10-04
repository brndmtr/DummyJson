import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("DUMMYJSON_BASE_URL", "https://dummyjson.com")
USERNAME = os.getenv("DUMMYJSON_USERNAME", "emilys")
PASSWORD = os.getenv("DUMMYJSON_PASSWORD", "emilyspass")

@pytest.fixture(scope="session")
def base_url():
    return BASE_URL.rstrip("/")

@pytest.fixture(scope="session")
def http():
    s = requests.Session()
    s.headers.update({"Accept": "application/json"})
    return s

@pytest.fixture(scope="session")
def tokens(http, base_url):
    r = http.post(f"{base_url}/auth/login", json={
        "username": USERNAME,
        "password": PASSWORD,
        "expiresInMins": 30
    })
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    j = r.json()
    assert j.get("accessToken"), "No accessToken in /auth/login response"
    assert j.get("refreshToken"), "No refreshToken in /auth/login response"
    return j

@pytest.fixture(scope="session")
def auth_http(http, tokens):
    http.headers.update({"Authorization": f"Bearer {tokens['accessToken']}" })
    return http

@pytest.fixture(scope="session")
def five_queries(http, base_url):
    """
    Готовим 5 поисковых строк, которые гарантированно дают результаты.
    Порядок кандидатов: brand -> category -> слова из title (>=3 символов).
    Каждый кандидат валидируем вызовом /products/search?q=... .
    """
    def search_has_results(q: str) -> bool:
        r = http.get(f"{base_url}/products/search", params={"q": q})
        if r.status_code != 200:
            return False
        items = r.json().get("products", [])
        return bool(items)

    r = http.get(f"{base_url}/products")
    r.raise_for_status()
    products = r.json().get("products", [])
    assert len(products) >= 5, "Need at least 5 products to prepare queries"

    queries, seen = [], set()

    for p in products:
        candidates = []

        # 1) brand
        if p.get("brand"):
            candidates.append(p["brand"])

        # 2) category
        if p.get("category"):
            candidates.append(p["category"])

        # 3) слова из title
        title = (p.get("title") or "").strip()
        if title:
            for w in title.replace("/", " ").replace("-", " ").split():
                # берем слова подлиннее и «осмысленные»
                if len(w) >= 3 and w.isascii():
                    candidates.append(w)

        # проверяем кандидаты
        for cand in candidates:
            q = cand.strip()
            qkey = q.lower()
            if not q or qkey in seen:
                continue
            if search_has_results(q):
                queries.append(q)
                seen.add(qkey)
                break  # для этого продукта достаточно одного удачного q

        if len(queries) == 5:
            break

    # если не набрали 5 — явно ругаемся, чтобы знать, что поменялся датасет
    assert len(queries) == 5, f"Prepared only {len(queries)} queries: {queries}"
    return queries