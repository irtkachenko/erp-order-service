from sqlalchemy.orm import Session
from app.models import Client
from app.schemas import ClientCreate
from fastapi import HTTPException, status


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)


def get_all_clients(db: Session) -> list[Client]:
    return db.query(Client).all()


def create_client(db: Session, schema: ClientCreate) -> Client:
    existing_client = db.query(Client).filter(
        (Client.email == schema.email) | (Client.phone == schema.phone)
    ).first()
    
    if existing_client:
        if existing_client.email == schema.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Клієнт з таким email вже існує."
            )
        if existing_client.phone == schema.phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Клієнт з таким номером телефону вже існує."
            )
            
    client = Client(**schema.model_dump())
    
    db.add(client)
    db.flush()
    db.refresh(client)
    return client