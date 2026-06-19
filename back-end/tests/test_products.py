import pytest


# ── helpers ────────────────────────────────────────────────────
def _create_product(client, **kwargs):
    payload = {"name": "Widget Pro", "price": "9.99", **kwargs}
    return client.post("/products/", json=payload)


# ── list ───────────────────────────────────────────────────────
def test_list_products_empty(client):
    r = client.get("/products/")
    assert r.status_code == 200
    assert r.json() == []


def test_list_products_returns_created(client):
    _create_product(client)
    r = client.get("/products/")
    assert r.status_code == 200
    assert len(r.json()) == 1


# ── create ─────────────────────────────────────────────────────
def test_create_product_minimal(client):
    r = _create_product(client)
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "Widget Pro"
    assert float(data["price"]) == 9.99
    assert data["description"] is None
    assert data["sku"].startswith("PRD-")
    assert "id" in data


def test_create_product_with_description(client):
    r = _create_product(client, description="High-quality widget")
    assert r.status_code == 201
    assert r.json()["description"] == "High-quality widget"


def test_create_product_invalid_price_zero(client):
    r = client.post("/products/", json={"name": "X", "price": "0"})
    assert r.status_code == 422


def test_create_product_invalid_price_negative(client):
    r = client.post("/products/", json={"name": "X", "price": "-5"})
    assert r.status_code == 422


def test_create_product_missing_name(client):
    r = client.post("/products/", json={"price": "10.00"})
    assert r.status_code == 422


def test_create_product_sku_is_unique(client):
    """Two products must receive different SKUs."""
    r1 = _create_product(client, name="A").json()
    r2 = _create_product(client, name="B").json()
    assert r1["sku"] != r2["sku"]


# ── update ─────────────────────────────────────────────────────
def test_update_product_price(client):
    created = _create_product(client).json()
    r = client.patch(f"/products/{created['id']}", json={"price": "19.99"})
    assert r.status_code == 200
    assert float(r.json()["price"]) == 19.99


def test_update_product_not_found(client):
    r = client.patch("/products/9999", json={"name": "X"})
    assert r.status_code == 404


# ── delete ─────────────────────────────────────────────────────
def test_delete_product(client):
    created = _create_product(client).json()
    r = client.delete(f"/products/{created['id']}")
    assert r.status_code == 204

    r2 = client.get("/products/")
    assert r2.json() == []


def test_delete_product_not_found(client):
    r = client.delete("/products/9999")
    assert r.status_code == 404
