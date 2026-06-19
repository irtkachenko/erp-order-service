from fastapi import HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal

from app.schemas import OrderCreate, OrderResponse, OrderProductItem
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order, OrderItem


def order_to_response(order: Order) -> OrderResponse:
    """Shared mapper: Order ORM → OrderResponse Pydantic."""
    return OrderResponse(
        id=order.id,
        client_id=order.client_id,
        total_price=order.total_price,
        products=[
            OrderProductItem(
                id=oi.product.id,
                name=oi.product.name,
                price=oi.product.price,
                quantity=oi.quantity,
            )
            for oi in order.order_items
        ],
    )


def create_new_order(db: Session, order_data: OrderCreate) -> OrderResponse:
    # ── Валідація клієнта ──────────────────────────────────────
    if order_data.client_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid client_id")

    client = client_repo.get_client_by_id(db, order_data.client_id)
    if client is None:
        raise HTTPException(
            status_code=404,
            detail=f"Client with id={order_data.client_id} not found",
        )

    # ── Валідація списку товарів ──────────────────────────────
    if not order_data.products:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one product.",
        )

    # ── Агрегуємо дублікати продуктів, якщо менеджер надіслав товар двома рядками ──
    # Замість сирого списку робимо мапу {product_id: total_quantity}
    aggregated_quantities: dict[int, int] = {}
    for p in order_data.products:
        if p.quantity <= 0:
            raise HTTPException(status_code=400, detail=f"Invalid quantity for product {p.product_id}")
        aggregated_quantities[p.product_id] = aggregated_quantities.get(p.product_id, 0) + p.quantity

    # ── Перевіряємо існування всіх товарів ─────────────────────
    unique_ids = list(aggregated_quantities.keys())
    products = product_repo.get_products_by_ids(db, unique_ids)

    if len(products) != len(unique_ids):
        found_ids = {p.id for p in products}
        missing_ids = sorted(set(unique_ids) - found_ids)
        raise HTTPException(
            status_code=400,
            detail=f"Products not found: {missing_ids}",
        )

    # ── Рахуємо точну суму (через Decimal) ──────────────────────────
    product_map = {p.id: p for p in products}
    total_price = Decimal("0.00")
    
    for prod_id, qty in aggregated_quantities.items():
        # Множимо точний Decimal на int кількості
        total_price += Decimal(str(product_map[prod_id].price)) * qty

    # ── Створюємо замовлення ────────────────────────────────────
    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
    )

    # Створюємо унікальні рядки OrderItem
    order.order_items = [
        OrderItem(
            product_id=prod_id,
            quantity=qty,
        )
        for prod_id, qty in aggregated_quantities.items()
    ]

    # Зв'язуємо об'єкти в пам'яті для уникнення N+1
    for oi in order.order_items:
        oi.product = product_map[oi.product_id]

    saved_order = order_repo.save_order(db, order)

    return order_to_response(saved_order)