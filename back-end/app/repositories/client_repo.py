from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models import Client
from app.schemas import ClientCreate


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)


def get_client_by_email_or_phone(
    db: Session, email: str, phone: str | None
) -> Client | None:
    """Return the first client matching the given email OR phone.
    Phone is only included in the filter when it is not None/empty —
    otherwise every client without a phone would match."""
    conditions = [Client.email == email]
    if phone:
        conditions.append(Client.phone == phone)
    return db.query(Client).filter(or_(*conditions)).first()


def get_all_clients(db: Session, skip: int = 0, limit: int = 50) -> list[Client]:
    return db.query(Client).offset(skip).limit(limit).all()


def create_client(db: Session, schema: ClientCreate) -> Client:
    client = Client(**schema.model_dump())
    db.add(client)
    db.flush()
    db.refresh(client)
    return client


def update_client(db: Session, client: Client, data: dict) -> Client:
    for field, value in data.items():
        setattr(client, field, value)
    db.flush()
    db.refresh(client)
    return client


def delete_client(db: Session, client: Client) -> None:
    db.delete(client)
    db.flush()
