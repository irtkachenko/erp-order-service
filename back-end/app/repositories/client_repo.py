from sqlalchemy import or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Client
from app.exceptions import ClientConflict


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)


def get_client_by_email_or_phone(
    db: Session, email: str, phone: str | None
) -> Client | None:
    conditions = [Client.email == email]
    if phone:
        conditions.append(Client.phone == phone)
    return db.query(Client).filter(or_(*conditions)).first()


def get_all_clients(db: Session, skip: int = 0, limit: int = 50) -> list[Client]:
    return db.query(Client).order_by(Client.id.asc()).offset(skip).limit(limit).all()


def create_client(db: Session, client: Client) -> None:
    """Додає клієнта в сесію та виконує flush."""
    db.add(client)
    try:
        db.flush()
    except IntegrityError as e:
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.") from e


def update_client(db: Session, client: Client, data: dict) -> None:
    """Оновлює поля клієнта та виконує flush."""
    for field, value in data.items():
        setattr(client, field, value)
    try:
        db.flush()
    except IntegrityError as e:
        raise ClientConflict("Клієнт з таким email або телефоном вже існує.") from e


def delete_client(db: Session, client: Client) -> None:
    """Позначає клієнта на видалення та виконує flush."""
    db.delete(client)
    try:
        db.flush()
    except IntegrityError as e:
        raise ClientConflict("Не вдалося видалити клієнта.") from e
