<<<<<<< HEAD
"""Integration tests for /orders endpoints."""

import pytest


@pytest.fixture(name="client_and_product_ids")
def client_and_product_ids_fixture(client):
    """Create a client and two products, return their IDs."""
    c_resp = client.post("/clients/", json={"name": "Client A", "email": "a@test.com"})
    client_id = c_resp.json()["id"]

    p1_resp = client.post("/products/", json={"name": "Product 1", "price": 10.0})
    p2_resp = client.post("/products/", json={"name": "Product 2", "price": 20.0})

    return client_id, p1_resp.json()["id"], p2_resp.json()["id"]


def test_create_order(client, client_and_product_ids):
    client_id, p1, p2 = client_and_product_ids
    response = client.post(
        "/orders/",
        json={
            "client_id": client_id,
            "products": [
                {"product_id": p1, "quantity": 2},
                {"product_id": p2, "quantity": 1},
            ],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["client_id"] == client_id
    # 10 * 2 + 20 * 1 = 40
    assert data["total_price"] == 40.0
    assert len(data["products"]) == 2


def test_create_order_with_single_product(client, client_and_product_ids):
    client_id, p1, _ = client_and_product_ids
    response = client.post(
        "/orders/",
        json={
            "client_id": client_id,
            "products": [{"product_id": p1, "quantity": 5}],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["total_price"] == 50.0  # 10 * 5
    assert data["products"][0]["quantity"] == 5


def test_list_orders(client, client_and_product_ids):
    client_id, p1, p2 = client_and_product_ids
    client.post(
        "/orders/",
        json={"client_id": client_id, "products": [{"product_id": p1, "quantity": 1}]},
    )
    client.post(
        "/orders/",
        json={
            "client_id": client_id,
            "products": [{"product_id": p2, "quantity": 3}],
        },
    )

    response = client.get("/orders/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_client_orders(client, client_and_product_ids):
    client_id, p1, _ = client_and_product_ids
    client.post(
        "/orders/",
        json={"client_id": client_id, "products": [{"product_id": p1, "quantity": 1}]},
    )

    response = client.get(f"/orders/{client_id}/orders/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_create_order_with_nonexistent_client(client, client_and_product_ids):
    _, p1, _ = client_and_product_ids
    response = client.post(
        "/orders/",
        json={
            "client_id": 99999,
            "products": [{"product_id": p1, "quantity": 1}],
        },
    )
    assert response.status_code == 404


def test_create_order_with_nonexistent_product(client, client_and_product_ids):
    client_id, _, _ = client_and_product_ids
    response = client.post(
        "/orders/",
        json={
            "client_id": client_id,
            "products": [{"product_id": 99999, "quantity": 1}],
        },
    )
    assert response.status_code == 400


def test_create_order_empty_products(client, client_and_product_ids):
    client_id, _, _ = client_and_product_ids
    response = client.post(
        "/orders/",
        json={"client_id": client_id, "products": []},
    )
    assert response.status_code == 422


def test_order_products_have_quantity(client, client_and_product_ids):
    client_id, p1, _ = client_and_product_ids
    response = client.post(
        "/orders/",
        json={
            "client_id": client_id,
            "products": [{"product_id": p1, "quantity": 3}],
        },
    )
    data = response.json()
    assert data["products"][0]["quantity"] == 3
=======
import pytest


# ── helpers ────────────────────────────────────────────────────
def _mk_client(c, email="buyer@example.com"):
    return c.post("/clients/", json={"name": "Buyer", "email": email}).json()


def _mk_product(c, name="Widget", price="10.00"):
    return c.post("/products/", json={"name": name, "price": price}).json()


def _create_order(c, client_id, items):
    return c.post("/orders/", json={"client_id": client_id, "items": items})


# ── list ───────────────────────────────────────────────────────
def test_list_orders_empty(client):
    r = client.get("/orders/")
    assert r.status_code == 200
    assert r.json() == []


# ── create ─────────────────────────────────────────────────────
def test_create_order_single_item(client):
    cl = _mk_client(client)
    pr = _mk_product(client)

    r = _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 1}])
    assert r.status_code == 201

    data = r.json()
    assert data["client_id"] == cl["id"]
    assert float(data["total_price"]) == 10.00
    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 1
    assert float(data["items"][0]["unit_price"]) == 10.00


def test_create_order_multiple_items_and_quantity(client):
    cl = _mk_client(client)
    p1 = _mk_product(client, name="A", price="5.00")
    p2 = _mk_product(client, name="B", price="3.00")

    r = _create_order(client, cl["id"], [
        {"product_id": p1["id"], "quantity": 2},
        {"product_id": p2["id"], "quantity": 3},
    ])
    assert r.status_code == 201
    # total = 2*5 + 3*3 = 19
    assert float(r.json()["total_price"]) == 19.00


def test_create_order_client_not_found(client):
    pr = _mk_product(client)
    r = _create_order(client, 99999, [{"product_id": pr["id"], "quantity": 1}])
    assert r.status_code == 404


def test_create_order_product_not_found(client):
    cl = _mk_client(client)
    r = _create_order(client, cl["id"], [{"product_id": 99999, "quantity": 1}])
    assert r.status_code == 400


def test_create_order_empty_items(client):
    cl = _mk_client(client)
    r = client.post("/orders/", json={"client_id": cl["id"], "items": []})
    assert r.status_code == 422


def test_create_order_invalid_quantity_zero(client):
    cl = _mk_client(client)
    pr = _mk_product(client)
    r = _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 0}])
    assert r.status_code == 422


# ── price snapshot ─────────────────────────────────────────────
def test_order_stores_price_snapshot(client):
    """unit_price must be the price at time of order, not current product price."""
    cl = _mk_client(client)
    pr = _mk_product(client, price="10.00")

    r = _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 1}])
    assert float(r.json()["items"][0]["unit_price"]) == 10.00

    # Update product price — existing order should not change
    client.patch(f"/products/{pr['id']}", json={"price": "99.00"})
    orders = client.get("/orders/").json()
    assert float(orders[0]["items"][0]["unit_price"]) == 10.00


# ── client orders ──────────────────────────────────────────────
def test_get_client_orders(client):
    cl = _mk_client(client)
    pr = _mk_product(client)
    _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 1}])

    r = client.get(f"/clients/{cl['id']}/orders")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_get_client_orders_not_found(client):
    r = client.get("/clients/99999/orders")
    assert r.status_code == 404


# ── delete ─────────────────────────────────────────────────────
def test_delete_order(client):
    cl = _mk_client(client)
    pr = _mk_product(client)
    order = _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 1}]).json()

    r = client.delete(f"/orders/{order['id']}")
    assert r.status_code == 204
    assert client.get("/orders/").json() == []


def test_delete_order_not_found(client):
    r = client.delete("/orders/99999")
    assert r.status_code == 404


# ── cannot delete product referenced by order ──────────────────
def test_delete_product_blocked_by_order(client):
    cl = _mk_client(client)
    pr = _mk_product(client)
    _create_order(client, cl["id"], [{"product_id": pr["id"], "quantity": 1}])

    r = client.delete(f"/products/{pr['id']}")
    assert r.status_code == 409
>>>>>>> antigravity
