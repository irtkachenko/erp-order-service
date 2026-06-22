from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.common.pagination import get_pagination
from app.schemas import OrderCreate, OrderUpdate, OrderResponse
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse])
def list_orders(
    pagination: dict = Depends(get_pagination),
    client_id: int | None = Query(None, gt=0, description="Filter by client ID"),
    db: Session = Depends(get_db),
):
    return order_service.get_all_orders(db, client_id=client_id, **pagination)


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
):
    return order_service.create_new_order(db, order_data)


@router.patch("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    db: Session = Depends(get_db),
):
    return order_service.update_existing_order(db, order_id, order_data)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
):
    order_service.delete_existing_order(db, order_id)
