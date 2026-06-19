from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import OrderCreate, OrderResponse
from app.services import order_service
from app.repositories import order_repo

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    orders = order_repo.get_all_orders(db)
    return [order_service.order_to_response(o) for o in orders]


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
):
    return order_service.create_new_order(db, order_data)


@router.get("/{client_id}/orders/", response_model=list[OrderResponse])
def get_client_orders(
    client_id: int,
    db: Session = Depends(get_db),
):
    orders = order_repo.get_orders_by_client_id(db, client_id)
    return [order_service.order_to_response(o) for o in orders]