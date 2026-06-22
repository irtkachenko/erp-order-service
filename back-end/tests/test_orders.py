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


def test_order_total_is_calculated_automatically_and_ignores_client_supplied_total(client):
    customer = create_client(client)
    monitor = create_product(client, "Monitor", 99.99)
    cable = create_product(client, "Cable", 4.50)

    response = client.post(
        "/orders/",
        json={
            "client_id": customer["id"],
            "total_price": "9999.99",
            "items": [
                {"product_id": monitor["id"], "quantity": 2},
                {"product_id": cable["id"]},
            ],
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["total_price"] == "204.48"
    assert next(item for item in order["items"] if item["name"] == "Cable")["quantity"] == 1


def test_order_snapshots_unit_price_when_product_price_changes(client):
    customer = create_client(client)
    product = create_product(client, "Desk", 100.00)

    response = client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    )
    assert response.status_code == 201
    order = response.json()

    response = client.patch(f"/products/{product['id']}", json={"price": 75.00})
    assert response.status_code == 200

    response = client.get("/orders/")

    assert response.status_code == 200
    saved_order = response.json()[0]
    assert saved_order["id"] == order["id"]
    assert saved_order["total_price"] == "100.00"
    assert saved_order["items"][0]["unit_price"] == "100.00"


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


def test_client_orders_only_returns_orders_for_requested_client(client):
    alice = create_client(client)
    bob_response = client.post(
        "/clients/",
        json={"name": "Bob", "email": "bob@example.com"},
    )
    assert bob_response.status_code == 201
    bob = bob_response.json()
    product = create_product(client, "Chair", 20.00)

    alice_order = client.post(
        "/orders/",
        json={"client_id": alice["id"], "items": [{"product_id": product["id"], "quantity": 1}]},
    ).json()
    bob_order = client.post(
        "/orders/",
        json={"client_id": bob["id"], "items": [{"product_id": product["id"], "quantity": 2}]},
    ).json()

    response = client.get(f"/clients/{alice['id']}/orders")

    assert response.status_code == 200
    assert response.json() == [alice_order]
    assert response.json()[0]["id"] != bob_order["id"]


def test_orders_list_is_paginated_and_newest_first(client):
    customer = create_client(client)
    product = create_product(client, "Desk", 99.99)
    for _ in range(3):
        response = client.post(
            "/orders/",
            json={
                "client_id": customer["id"],
                "items": [{"product_id": product["id"], "quantity": 1}],
            },
        )
        assert response.status_code == 201

    response = client.get("/orders/?skip=1&limit=1")

    assert response.status_code == 200
    assert [order["id"] for order in response.json()] == [2]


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


def test_order_validation_rejects_empty_items_and_invalid_quantities(client):
    customer = create_client(client)
    product = create_product(client, "Chair", 20.00)

    empty_items = client.post("/orders/", json={"client_id": customer["id"], "items": []})
    zero_quantity = client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 0}]},
    )
    too_large_quantity = client.post(
        "/orders/",
        json={
            "client_id": customer["id"],
            "items": [{"product_id": product["id"], "quantity": 1000}],
        },
    )
    invalid_product_id = client.post(
        "/orders/",
        json={"client_id": customer["id"], "items": [{"product_id": 0, "quantity": 1}]},
    )

    assert empty_items.status_code == 422
    assert zero_quantity.status_code == 422
    assert too_large_quantity.status_code == 422
    assert invalid_product_id.status_code == 422


def test_concurrent_order_creation_race_condition(client):
    """Перевіряє, що при конкурентному створенні замовлень не виникає помилок
    через одночасне зменшення кількості товару (якщо б був сток)."""
    customer = create_client(client)
    product = create_product(client, "Chair", 20.00)

    import concurrent.futures

    def create_order(_):
        response = client.post(
            "/orders/",
            json={
                "client_id": customer["id"],
                "items": [{"product_id": product["id"], "quantity": 1}],
            },
        )
        return response.status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        statuses = list(executor.map(create_order, range(5)))

    created = [s for s in statuses if s == 201]
    assert len(created) == 5, f"Expected 5 created, got {len(created)}: {statuses}"


def test_failed_order_creation_does_not_persist_partial_order(client):
    customer = create_client(client)
    existing_product = create_product(client, "Chair", 20.00)

    response = client.post(
        "/orders/",
        json={
            "client_id": customer["id"],
            "items": [
                {"product_id": existing_product["id"], "quantity": 1},
                {"product_id": 999, "quantity": 1},
            ],
        },
    )
    assert response.status_code == 404

    response = client.get("/orders/")

    assert response.status_code == 200
    assert response.json() == []
