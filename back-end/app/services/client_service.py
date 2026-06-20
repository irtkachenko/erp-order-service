import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ClientCreate, ClientUpdate, ClientResponse
from app.repositories import client_repo
from app.models import Client
from app.exceptions import ClientNotFound, ClientConflict

logger = logging.getLogger(__name__)


def require_client(db: Session, client_id: int) -> Client:
    """Return the client or raise ClientNotFound."""
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)
    return client


def create_new_client(db: Session, schema: ClientCreate) -> ClientResponse:
    # Business logic: validate uniqueness of email / phone (fast pre-check)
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

    # Guard against race condition: catch DB-level uniqueness violation
    try:
        client = Client(**schema.model_dump())
        saved = client_repo.create_client(db, client)
        db.commit()
        return ClientResponse.model_validate(saved)
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Client creation failed (email=%s, phone=%s)",
            schema.email,
            schema.phone,
        )
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.")


def update_client(db: Session, client: Client, schema: ClientUpdate) -> ClientResponse:
    data = schema.model_dump(exclude_unset=True)
    try:
        updated = client_repo.update_client(db, client, data)
        db.commit()
        return ClientResponse.model_validate(updated)
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Client update failed (id=%d, email=%s)",
            client.id,
            schema.email,
        )
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.")


def delete_client(db: Session, client: Client) -> None:
    try:
        client_repo.delete_client(db, client)
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.exception("Client deletion failed (id=%d)", client.id)
        raise ClientConflict("Не вдалося видалити клієнта.")