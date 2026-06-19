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