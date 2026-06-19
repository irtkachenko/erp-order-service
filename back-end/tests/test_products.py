"""Integration tests for /products endpoints."""


def test_create_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "Widget Pro",
            "description": "A premium widget",
            "price": 29.99,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Widget Pro"
    assert data["price"] == 29.99
    assert data["sku"].startswith("PRD-")
    assert "id" in data


def test_list_products(client):
    client.post("/products/", json={"name": "A", "price": 10.0})
    client.post("/products/", json={"name": "B", "price": 20.0})

    response = client.get("/products/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_create_product_zero_price(client):
    response = client.post(
        "/products/",
        json={"name": "Free", "price": 0},
    )
    assert response.status_code == 422


def test_create_product_negative_price(client):
    response = client.post(
        "/products/",
        json={"name": "Bad", "price": -5.0},
    )
    assert response.status_code == 422


def test_create_product_missing_name(client):
    response = client.post(
        "/products/",
        json={"price": 10.0},
    )
    assert response.status_code == 422