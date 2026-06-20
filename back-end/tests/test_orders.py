def create_client(client):
    response = client.post(
        "/clients/",
        json={"name": "Alice", "email": "alice@example.com"},
    )
    assert response.status_code == 201
    return response.json()


def create_product(client, name, price):
    response = client.post(
        "/products/",
        json={"name": name, "description": None, "price": price},
    )
    assert response.status_code == 201
    return response.json()


def test_create_order_aggregates_items_and_snapshots_prices(client):
    customer = create_client(client)
    keyboard = create_product(client, "Keyboard", 10.00)
    mouse = create_product(client, "Mouse", 5.50)

    response = client.post(
        "/orders/",
        json={
            "client_id": customer["id"],
            "items": [
                {"product_id": keyboard["id"], "quantity": 1},
                {"product_id": keyboard["id"], "quantity": 2},
                {"product_id": mouse["id"], "quantity": 1},
            ],
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["client_id"] == customer["id"]
    assert order["total_price"] == "35.50"
    assert len(order["items"]) == 2
    assert {item["name"] for item in order["items"]} == {"Keyboard", "Mouse"}
    assert next(item for item in order["items"] if item["name"] == "Keyboard")["quantity"] == 3


def test_list_orders_and_client_orders(client):
    customer = create_client(client)
    product = create_product(client, "Desk", 99.99)
    client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    )

    response = client.get("/orders/")
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get(f"/clients/{customer['id']}/orders")
    assert response.status_code == 200
    assert response.json()[0]["total_price"] == "99.99"


def test_order_validation_missing_entities_and_delete(client):
    response = client.post("/orders/", json={"client_id": 999, "items": [{"product_id": 1}]})
    assert response.status_code == 404

    customer = create_client(client)
    response = client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": 999, "quantity": 1}]},
    )
    assert response.status_code == 404

    product = create_product(client, "Chair", 20.00)
    response = client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    )
    assert response.status_code == 201
    order_id = response.json()["id"]

    response = client.delete(f"/orders/{order_id}")
    assert response.status_code == 204

    response = client.delete(f"/orders/{order_id}")
    assert response.status_code == 404
