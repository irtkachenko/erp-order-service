def test_create_list_update_and_delete_client(client):
    response = client.post(
        "/clients/",
        json={"name": "Alice", "email": "alice@example.com", "phone": "+380501112233"},
    )
    assert response.status_code == 201
    created = response.json()
    assert created["id"] == 1
    assert created["email"] == "alice@example.com"

    response = client.get("/clients/")
    assert response.status_code == 200
    assert response.json() == [created]

    response = client.patch(
        "/clients/1",
        json={"name": "Alice Updated", "phone": "+380501112234"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Alice Updated"
    assert response.json()["phone"] == "+380501112234"

    response = client.delete("/clients/1")
    assert response.status_code == 204

    response = client.get("/clients/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_client_rejects_duplicate_email(client):
    payload = {"name": "Alice", "email": "alice@example.com"}
    assert client.post("/clients/", json=payload).status_code == 201

    response = client.post("/clients/", json={**payload, "name": "Other Alice"})
    assert response.status_code == 409
    assert "detail" in response.json()


def test_create_client_rejects_duplicate_phone(client):
    first = {
        "name": "Alice",
        "email": "alice@example.com",
        "phone": "+380501112233",
    }
    second = {
        "name": "Bob",
        "email": "bob@example.com",
        "phone": "+380501112233",
    }

    assert client.post("/clients/", json=first).status_code == 201

    response = client.post("/clients/", json=second)

    assert response.status_code == 409
    assert "detail" in response.json()


def test_update_client_rejects_duplicate_email_and_phone(client):
    assert client.post(
        "/clients/",
        json={"name": "Alice", "email": "alice@example.com", "phone": "+380501112233"},
    ).status_code == 201
    assert client.post(
        "/clients/",
        json={"name": "Bob", "email": "bob@example.com", "phone": "+380501112234"},
    ).status_code == 201

    email_response = client.patch("/clients/2", json={"email": "alice@example.com"})
    phone_response = client.patch("/clients/2", json={"phone": "+380501112233"})

    assert email_response.status_code == 409
    assert phone_response.status_code == 409


def test_clients_list_pagination_is_stable(client):
    for idx in range(3):
        response = client.post(
            "/clients/",
            json={"name": f"Client {idx}", "email": f"client{idx}@example.com"},
        )
        assert response.status_code == 201

    response = client.get("/clients/?skip=1&limit=1")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [2]


def test_client_validation_and_not_found(client):
    response = client.post(
        "/clients/",
        json={"name": "", "email": "not-an-email", "phone": "123"},
    )
    assert response.status_code == 422

    response = client.patch("/clients/999", json={"name": "Missing"})
    assert response.status_code == 404

    response = client.delete("/clients/999")
    assert response.status_code == 404

    response = client.get("/clients/999/orders")
    assert response.status_code == 404
