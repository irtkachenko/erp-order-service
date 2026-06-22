from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.common.pagination import get_pagination
from app.schemas import ClientCreate, ClientUpdate, ClientResponse, OrderResponse
from app.services import client_service

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=list[ClientResponse])
def list_clients(
    pagination: dict = Depends(get_pagination),
    db: Session = Depends(get_db),
):
    return client_service.get_all_clients(db, **pagination)


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    db: Session = Depends(get_db),
):
    return client_service.get_client_by_id(db, client_id)


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(schema: ClientCreate, db: Session = Depends(get_db)):
    return client_service.create_new_client(db, schema)


@router.patch("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    schema: ClientUpdate,
    db: Session = Depends(get_db),
):
    return client_service.update_existing_client(db, client_id, schema)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    db: Session = Depends(get_db),
):
    client_service.delete_existing_client(db, client_id)


@router.get("/{client_id}/orders", response_model=list[OrderResponse])
def get_client_orders(
    client_id: int,
    pagination: dict = Depends(get_pagination),
    db: Session = Depends(get_db),
):
    return client_service.get_orders_by_client(db, client_id, **pagination)
