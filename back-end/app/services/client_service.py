from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.schemas import ClientCreate, ClientResponse
from app.repositories import client_repo


def create_new_client(db: Session, schema: ClientCreate) -> ClientResponse:
    # Business logic: validate uniqueness of email / phone
    existing = client_repo.get_client_by_email_or_phone(
        db,
        email=schema.email,
        phone=schema.phone,
    )

    if existing:
        if existing.email == schema.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Клієнт з таким email вже існує.",
            )
        if existing.phone == schema.phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Клієнт з таким номером телефону вже існує.",
            )

    client = client_repo.create_client(db, schema)
    return ClientResponse.model_validate(client)
