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


def test_client_validation_and_not_found(client):
    response = client.post(
        "/clients/",
        json={"name": "", "email": "not-an-email", "phone": "123"},
    )
    assert response.status_code == 422

    response = client.patch("/clients/999", json={"name": "Missing"})
    assert response.status_code == 404
