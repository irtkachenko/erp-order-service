import logging

from sqlalchemy.orm import Session

from app.schemas import ClientCreate, ClientUpdate
from app.repositories import client_repo, order_repo
from app.models import Client, Order
from app.exceptions import ClientNotFound, ClientConflict
from app.common.cache import clients_cache

logger = logging.getLogger(__name__)


def _require_client(db: Session, client_id: int) -> Client:
    """Повертає клієнта або підіймає ClientNotFound."""
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)
    return client


def get_client_by_id(db: Session, client_id: int) -> Client:
    """Повертає клієнта за id. Підіймає ClientNotFound, якщо клієнт відсутній."""
    return _require_client(db, client_id)


def get_all_clients(db: Session, skip: int = 0, limit: int = 50) -> list[Client]:
    """Повертає всіх клієнтів з кешуванням (TTL 60 с)."""
    cache_key = f"all:{skip}:{limit}"
    if cache_key in clients_cache:
        logger.debug("Cache hit for clients")
        return clients_cache[cache_key]

    clients = client_repo.get_all_clients(db, skip=skip, limit=limit)
    clients_cache[cache_key] = clients
    return clients


def get_orders_by_client(
    db: Session, client_id: int, skip: int = 0, limit: int = 50
) -> list[Order]:
    """Повертає замовлення клієнта з пагінацією на рівні БД.

    Підіймає ClientNotFound, якщо клієнт відсутній.
    """
    _require_client(db, client_id)
    return order_repo.get_orders_by_client_id(db, client_id, skip=skip, limit=limit)


def create_new_client(db: Session, schema: ClientCreate) -> Client:
    """Створює клієнта з перевіркою на дублікат email/phone."""
    existing = client_repo.get_client_by_email_or_phone(
        db,
        email=schema.email,
        phone=schema.phone,
    )

    if existing:
        if existing.email == schema.email:
            raise ClientConflict("Клієнт з таким email вже існує.")
        if existing.phone and existing.phone == schema.phone:
            raise ClientConflict("Клієнт з таким номером телефону вже існує.")

    client = Client(**schema.model_dump())
    client_repo.create_client(db, client)
    clients_cache.clear()
    return client


def update_existing_client(db: Session, client_id: int, schema: ClientUpdate) -> Client:
    """Оновлює клієнта. Підіймає ClientNotFound, якщо клієнт відсутній."""
    client = _require_client(db, client_id)
    data = schema.model_dump(exclude_unset=True)

    # Перевірка на дублікат email/phone до оновлення
    if "email" in data or "phone" in data:
        existing = client_repo.get_client_by_email_or_phone(
            db,
            email=data.get("email", client.email),
            phone=data.get("phone", client.phone),
        )
        if existing and existing.id != client_id:
            if existing.email == data.get("email", client.email):
                raise ClientConflict("Клієнт з таким email вже існує.")
            if existing.phone and existing.phone == data.get("phone", client.phone):
                raise ClientConflict("Клієнт з таким номером телефону вже існує.")

    client_repo.update_client(db, client, data)
    clients_cache.clear()
    return client


def delete_existing_client(db: Session, client_id: int) -> None:
    """Видаляє клієнта. Підіймає ClientNotFound, якщо клієнт відсутній."""
    client = _require_client(db, client_id)
    client_repo.delete_client(db, client)
    clients_cache.clear()
