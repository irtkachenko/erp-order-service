<<<<<<< HEAD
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
=======
import pytest


# ── helpers ────────────────────────────────────────────────────
def _create_client(client, **kwargs):
    payload = {"name": "Test Client", "email": "test@example.com", **kwargs}
    return client.post("/clients/", json=payload)


# ── list ───────────────────────────────────────────────────────
def test_list_clients_empty(client):
    r = client.get("/clients/")
    assert r.status_code == 200
    assert r.json() == []


def test_list_clients_returns_created(client):
    _create_client(client)
    r = client.get("/clients/")
    assert r.status_code == 200
    assert len(r.json()) == 1


# ── create ─────────────────────────────────────────────────────
def test_create_client_minimal(client):
    r = _create_client(client)
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "Test Client"
    assert data["email"] == "test@example.com"
    assert data["phone"] is None
    assert "id" in data


def test_create_client_with_phone(client):
    r = _create_client(client, phone="+380991234567")
    assert r.status_code == 201
    assert r.json()["phone"] == "+380991234567"


def test_create_client_invalid_email(client):
    r = client.post("/clients/", json={"name": "X", "email": "not-an-email"})
    assert r.status_code == 422


def test_create_client_duplicate_email(client):
    _create_client(client, email="dup@example.com")
    r = _create_client(client, email="dup@example.com")
    assert r.status_code in (400, 409)


def test_create_client_duplicate_phone(client):
    _create_client(client, email="a@example.com", phone="+380991111111")
    r = _create_client(client, email="b@example.com", phone="+380991111111")
    assert r.status_code in (400, 409)


def test_create_client_null_phone_no_duplicate(client):
    """Two clients without a phone should both be allowed."""
    _create_client(client, email="a@example.com")
    r = _create_client(client, email="b@example.com")
    assert r.status_code == 201


# ── update ─────────────────────────────────────────────────────
def test_update_client_name(client):
    created = _create_client(client).json()
    r = client.patch(f"/clients/{created['id']}", json={"name": "Updated Name"})
    assert r.status_code == 200
    assert r.json()["name"] == "Updated Name"


def test_update_client_not_found(client):
    r = client.patch("/clients/9999", json={"name": "X"})
    assert r.status_code == 404


# ── delete ─────────────────────────────────────────────────────
def test_delete_client(client):
    created = _create_client(client).json()
    r = client.delete(f"/clients/{created['id']}")
    assert r.status_code == 204

    r2 = client.get("/clients/")
    assert r2.json() == []


def test_delete_client_not_found(client):
    r = client.delete("/clients/9999")
    assert r.status_code == 404
>>>>>>> antigravity
