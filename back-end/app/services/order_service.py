from fastapi import HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal

from app.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order, OrderItem


def build_order_response(order: Order) -> OrderResponse:
    """Convert an Order ORM object into an OrderResponse schema."""
    return OrderResponse(
        id=order.id,
        client_id=order.client_id,
        total_price=order.total_price,
        items=[
            OrderItemResponse(
                product_id=item.product_id,
                name=item.product.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
            )
            for item in order.items
        ],
    )


def create_new_order(db: Session, order_data: OrderCreate) -> OrderResponse:
    # ── Validate client exists ──────────────────────────────────
    client = client_repo.get_client_by_id(db, order_data.client_id)
    if client is None:
        raise HTTPException(
            status_code=404,
            detail=f"Client with id={order_data.client_id} not found",
        )

    # ── Validate all products exist ─────────────────────────────
    unique_ids = {item.product_id for item in order_data.items}
    products   = product_repo.get_products_by_ids(db, list(unique_ids))

    if len(products) != len(unique_ids):
        missing = sorted(unique_ids - {p.id for p in products})
        raise HTTPException(
            status_code=400,
            detail=f"Products not found: {missing}",
        )

    # ── Build order items with price snapshot ───────────────────
    product_map = {p.id: p for p in products}

    order_items = [
        OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=product_map[item.product_id].price,
        )
        for item in order_data.items
    ]

    total_price = sum(i.unit_price * i.quantity for i in order_items)

    # ── Створюємо замовлення ────────────────────────────────────
    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
        items=order_items,
    )

    saved = order_repo.save_order(db, order)
    return build_order_response(saved)