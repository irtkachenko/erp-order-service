from sqlalchemy.orm import Session
from app.models import Client
from app.schemas import ClientCreate


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)


def get_client_by_email_or_phone(db: Session, email: str, phone: str | None) -> Client | None:
    return db.query(Client).filter(
        (Client.email == email) | (Client.phone == phone)
    ).first()


def get_all_clients(db: Session) -> list[Client]:
    return db.query(Client).all()


def create_client(db: Session, schema: ClientCreate) -> Client:
    client = Client(**schema.model_dump())
    db.add(client)
    db.flush()
    db.refresh(client)
    return client
