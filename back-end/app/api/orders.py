from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import OrderCreate, OrderResponse
from app.services import order_service
from app.services.order_service import build_order_response
from app.repositories import order_repo

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse])
def list_orders(
    skip:  int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db:    Session = Depends(get_db),
):
    orders = order_repo.get_all_orders(db, skip=skip, limit=limit)
    return [build_order_response(o) for o in orders]


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    db:         Session = Depends(get_db),
):
    return order_service.create_new_order(db, order_data)


@router.delete("/{order_id}", status_code=204)
def delete_order(
    order_id: int,
    db:       Session = Depends(get_db),
):
    order = order_repo.get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Order with id={order_id} not found")
    order_repo.delete_order(db, order)