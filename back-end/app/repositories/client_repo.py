import logging

from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Client
from app.exceptions import ClientConflict

logger = logging.getLogger(__name__)


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)


def get_client_by_id_with_lock(db: Session, client_id: int) -> Client | None:
    """Повертає клієнта з блокуванням рядка (FOR UPDATE)."""
    stmt = select(Client).where(Client.id == client_id).with_for_update()
    return db.scalar(stmt)


def get_client_by_email_or_phone(
    db: Session, email: str, phone: str | None
) -> Client | None:
    conditions = [Client.email == email]
    if phone:
        conditions.append(Client.phone == phone)
    stmt = select(Client).where(or_(*conditions))
    return db.scalar(stmt)


def get_all_clients(db: Session, skip: int = 0, limit: int = 50) -> list[Client]:
    stmt = (
        select(Client)
        .order_by(Client.id.asc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def create_client(db: Session, client: Client) -> None:
    """Додає клієнта в сесію та виконує flush."""
    db.add(client)
    try:
        db.flush()
    except IntegrityError as e:
        logger.warning("IntegrityError creating client email=%s: %s", client.email, e)
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.") from e


def update_client(db: Session, client: Client, data: dict) -> None:
    """Оновлює поля клієнта та виконує flush."""
    client_id = client.id  # зберігаємо до flush, щоб уникнути PendingRollbackError
    for field, value in data.items():
        setattr(client, field, value)
    try:
        db.flush()
    except IntegrityError as e:
        logger.warning("IntegrityError updating client id=%d: %s", client_id, e)
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.") from e


def delete_client(db: Session, client: Client) -> None:
    """Позначає клієнта на видалення та виконує flush."""
    db.delete(client)
    try:
        db.flush()
    except IntegrityError as e:
        logger.warning("IntegrityError deleting client id=%d: %s", client.id, e)
        raise ClientConflict("Не вдалося видалити клієнта.") from e
