from sqlalchemy.orm import Session
from app.models import Client
from app.schemas import ClientCreate


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.query(Client).filter(Client.id == client_id).first()


def get_all_clients(db: Session) -> list[Client]:
    return db.query(Client).all()


def create_client(db: Session, schema: ClientCreate) -> Client:
    client = Client(
        name=schema.name,
        email=schema.email,
        phone=schema.phone,
    )
    db.add(client)
    db.flush()
    db.refresh(client)
    return client