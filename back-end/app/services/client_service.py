import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ClientCreate, ClientUpdate, ClientResponse
from app.repositories import client_repo
from app.models import Client

logger = logging.getLogger(__name__)


def create_new_client(db: Session, schema: ClientCreate) -> ClientResponse:
    # Business logic: validate uniqueness of email / phone (fast pre-check)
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
        if existing.phone and existing.phone == schema.phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Клієнт з таким номером телефону вже існує.",
            )

    # Guard against race condition: catch DB-level uniqueness violation
    try:
        client = client_repo.create_client(db, schema)
        return ClientResponse.model_validate(client)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Клієнт з таким email або телефоном вже існує.",
        )


def update_client(db: Session, client: Client, schema: ClientUpdate) -> ClientResponse:
    data = schema.model_dump(exclude_unset=True)
    try:
        updated = client_repo.update_client(db, client, data)
        return ClientResponse.model_validate(updated)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Клієнт з таким email або телефоном вже існує.",
        )