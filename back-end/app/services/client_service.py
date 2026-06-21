import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ClientCreate, ClientUpdate
from app.repositories import client_repo
from app.models import Client, Order
from app.exceptions import ClientNotFound, ClientConflict

logger = logging.getLogger(__name__)


def get_all_clients(db: Session, skip: int = 0, limit: int = 50) -> list[Client]:
    """Return all clients as SQLAlchemy model instances."""
    return client_repo.get_all_clients(db, skip=skip, limit=limit)


def get_orders_by_client(
    db: Session, client_id: int, skip: int = 0, limit: int = 50
) -> list[Order]:
    """Return all orders belonging to the given client using SQLAlchemy relationship.

    Raises ``ClientNotFound`` if the client does not exist.
    """
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)

    sorted_orders = sorted(client.orders, key=lambda o: o.id)
    return sorted_orders[skip : skip + limit]


def require_client(db: Session, client_id: int) -> Client:
    """Повертає клієнта або викликає ClientNotFound."""
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)
    return client


def create_new_client(db: Session, schema: ClientCreate) -> Client:
    """Create a new client with duplicate email/phone validation.

    Returns the SQLAlchemy ``Client`` model (not a response schema).
    """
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

    try:
        client = Client(**schema.model_dump())
        saved = client_repo.create_client(db, client)
        db.flush()
        return saved
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Client creation failed (email=%s, phone=%s)",
            schema.email,
            schema.phone,
        )
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.")


def update_client(db: Session, client: Client, schema: ClientUpdate) -> Client:
    """Update an existing client.

    Returns the updated SQLAlchemy ``Client`` model.
    """
    data = schema.model_dump(exclude_unset=True)
    try:
        updated = client_repo.update_client(db, client, data)
        db.flush()
        return updated
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Client update failed (id=%d, email=%s)",
            client.id,
            schema.email,
        )
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.")


def delete_client(db: Session, client: Client) -> None:
    """Delete a client.

    The caller (router / ``get_db`` lifecycle) is responsible for committing.
    """
    try:
        client_repo.delete_client(db, client)
        db.flush()
    except IntegrityError:
        db.rollback()
        logger.exception("Client deletion failed (id=%d)", client.id)
        raise ClientConflict("Не вдалося видалити клієнта.")