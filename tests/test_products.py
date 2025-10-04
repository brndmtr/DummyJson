import pytest

def test_products_min_count_and_fields(http, base_url):
    r = http.get(f"{base_url}/products")
    assert r.status_code == 200
    products = r.json().get("products", [])
    assert len(products) >= 5, "Less than 5 products"
    for p in products:
        assert p.get("title"), "Product missing title"
        assert p.get("description"), "Product missing description"
        assert isinstance(p.get("price"), (int, float)), "Product price is missing or not numeric"

@pytest.mark.parametrize("idx", range(5))
def test_search_parametrized(http, base_url, five_queries, idx):
    q = five_queries[idx]
    r = http.get(f"{base_url}/products/search", params={"q": q})
    assert r.status_code == 200, f"Search failed for {q}"
    items = r.json().get("products", [])
    assert items, f"No results for '{q}'"
    ql = q.lower()
    assert any(ql in (it.get("title","") + " " + it.get("description","")).lower() for it in items), f"No items contain '{q}'"
