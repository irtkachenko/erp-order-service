from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import OrderCreate, OrderResponse
from app.services import order_service
from app.repositories import order_repo
from app.exceptions import OrderNotFound

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse])
def list_orders(
    skip:      int = Query(0, ge=0),
    limit:     int = Query(50, ge=1, le=200),
    client_id: int | None = Query(None, gt=0, description="Filter by client ID"),
    db:        Session = Depends(get_db),
):
    if client_id is not None:
        orders = order_repo.get_orders_by_client_id(db, client_id, skip=skip, limit=limit)
    else:
        orders = order_repo.get_all_orders(db, skip=skip, limit=limit)
    return [order_service.build_order_response(o) for o in orders]


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db:         Session = Depends(get_db),
):
    return order_service.create_new_order(db, order_data)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(
    order_id: int,
    db:       Session = Depends(get_db),
):
    order = order_repo.get_order_by_id(db, order_id)
    if order is None:
        raise OrderNotFound(order_id)
    order_service.delete_order(db, order)