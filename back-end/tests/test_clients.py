"""Integration tests for /clients endpoints."""


def test_create_client(client):
    response = client.post(
        "/clients/",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+380501234567",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert data["phone"] == "+380501234567"
    assert "id" in data


def test_create_client_duplicate_email(client):
    client.post(
        "/clients/",
        json={"name": "John", "email": "dup@example.com"},
    )
    response = client.post(
        "/clients/",
        json={"name": "Jane", "email": "dup@example.com"},
    )
    assert response.status_code == 400
    assert "email" in response.json()["detail"].lower()


def test_list_clients(client):
    client.post("/clients/", json={"name": "Alice", "email": "alice@test.com"})
    client.post("/clients/", json={"name": "Bob", "email": "bob@test.com"})

    response = client.get("/clients/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_create_client_invalid_email(client):
    response = client.post(
        "/clients/",
        json={"name": "Bad", "email": "not-an-email"},
    )
    assert response.status_code == 422


def test_create_client_missing_name(client):
    response = client.post(
        "/clients/",
        json={"email": "test@test.com"},
    )
    assert response.status_code == 422