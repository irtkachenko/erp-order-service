def create_product(client, name="Widget", price=12.50):
    response = client.post(
        "/products/",
        json={"name": name, "description": "Useful", "price": price},
    )
    assert response.status_code == 201
    return response.json()


def test_create_list_update_and_delete_product(client):
    product = create_product(client)
    assert product["sku"].startswith("PRD-")
    assert product["price"] == "12.50"

    response = client.get("/products/")
    assert response.status_code == 200
    assert response.json() == [product]

    response = client.patch("/products/1", json={"price": 8.75, "description": None})
    assert response.status_code == 200
    assert response.json()["price"] == "8.75"
    assert response.json()["description"] is None

    response = client.delete("/products/1")
    assert response.status_code == 204


def test_product_validation_and_not_found(client):
    response = client.post("/products/", json={"name": "Bad", "price": -1})
    assert response.status_code == 422

    response = client.post("/products/", json={"name": "", "price": 1})
    assert response.status_code == 422

    response = client.post("/products/", json={"name": "Too precise", "price": 1.999})
    assert response.status_code == 422

    response = client.patch("/products/999", json={"name": "Missing"})
    assert response.status_code == 404

    response = client.delete("/products/999")
    assert response.status_code == 404


def test_update_product_validation(client):
    product = create_product(client)

    response = client.patch(f"/products/{product['id']}", json={"price": 0})

    assert response.status_code == 422


def test_products_list_pagination_is_stable(client):
    first = create_product(client, name="First", price=1.00)
    second = create_product(client, name="Second", price=2.00)
    third = create_product(client, name="Third", price=3.00)

    response = client.get("/products/?skip=1&limit=1")

    assert response.status_code == 200
    assert response.json() == [second]
    assert [first["id"], second["id"], third["id"]] == [1, 2, 3]


def test_delete_product_referenced_by_order_returns_conflict(client):
    client.post("/clients/", json={"name": "Alice", "email": "alice@example.com"})
    product = create_product(client)
    client.post(
        "/orders/",
        json={"client_id": 1, "items": [{"product_id": product["id"], "quantity": 1}]},
    )

    response = client.delete(f"/products/{product['id']}")
    assert response.status_code == 409
