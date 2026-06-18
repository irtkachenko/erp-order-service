from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas import OrderCreate, OrderResponse, OrderProductItem
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order


def create_new_order(db: Session, order_data: OrderCreate) -> OrderResponse:
    # ── Validate client exists ──────────────────────────────────
    if order_data.client_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid client_id")

    client = client_repo.get_client_by_id(db, order_data.client_id)
    if client is None:
        raise HTTPException(
            status_code=404,
            detail=f"Client with id={order_data.client_id} not found",
        )

    # ── Validate product list is not empty ──────────────────────
    if not order_data.product_ids:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one product.",
        )

    # ── Deduplicate & validate all products exist ───────────────
    unique_input_ids = set(order_data.product_ids)
    products = product_repo.get_products_by_ids(db, list(unique_input_ids))

    if len(products) != len(unique_input_ids):
        missing_ids = sorted(unique_input_ids - {p.id for p in products})
        raise HTTPException(
            status_code=400,
            detail=f"Products not found: {missing_ids}",
        )

    # ── Build order with correct total & products ───────────────
    product_map = {p.id: p for p in products}
    total_price = sum(product_map[p_id].price for p_id in order_data.product_ids)

    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
    )
    order.products = [product_map[p_id] for p_id in order_data.product_ids]

    saved_order = order_repo.save_order(db, order)

    # ── Build response ──────────────────────────────────────────
    return OrderResponse(
        id=saved_order.id,
        client_id=saved_order.client_id,
        total_price=saved_order.total_price,
        products=saved_order.products  
    )