from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ClientCreate, ClientUpdate, ClientResponse, OrderResponse
from app.repositories import client_repo, order_repo
from app.services import client_service, order_service

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=list[ClientResponse])
def list_clients(
    skip:  int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db:    Session = Depends(get_db),
):
    clients = client_repo.get_all_clients(db, skip=skip, limit=limit)
    return [ClientResponse.model_validate(c) for c in clients]


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(schema: ClientCreate, db: Session = Depends(get_db)):
    return client_service.create_new_client(db, schema)


@router.patch("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    schema:    ClientUpdate,
    db:        Session = Depends(get_db),
):
    client = client_service.require_client(db, client_id)
    return client_service.update_client(db, client, schema)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    db:        Session = Depends(get_db),
):
    client = client_service.require_client(db, client_id)
    client_service.delete_client(db, client)


@router.get("/{client_id}/orders", response_model=list[OrderResponse])
def get_client_orders(
    client_id: int,
    db:        Session = Depends(get_db),
):
    """Returns all orders belonging to the given client."""
    client_service.require_client(db, client_id)
    orders = order_repo.get_orders_by_client_id(db, client_id)
    return [order_service.build_order_response(o) for o in orders]