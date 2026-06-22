import logging
from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session

from app.schemas import OrderCreate, OrderUpdate
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order, OrderItem, Product
from app.exceptions import (
    ClientNotFound,
    OrderNotFound,
    ProductsNotFound,
)

logger = logging.getLogger(__name__)


def _validate_client(db: Session, client_id: int, for_update: bool = False) -> None:
    """Підіймає ClientNotFound, якщо клієнт відсутній.
    
    Якщо for_update=True — блокує рядок клієнта (FOR UPDATE),
    щоб запобігти race condition з видаленням під час створення замовлення.
    """
    if for_update:
        client = client_repo.get_client_by_id_with_lock(db, client_id)
    else:
        client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)


def _aggregate_items(order_data: OrderCreate) -> dict[int, int]:
    """Агрегує дублікати product_id (сумує кількість)."""
    aggregated: dict[int, int] = defaultdict(int)
    for item in order_data.items:
        aggregated[item.product_id] += item.quantity
    return dict(aggregated)


def _validate_products(db: Session, product_ids: list[int]) -> dict[int, Product]:
    """Отримує товари за id з блокуванням рядків (FOR UPDATE).
    Підіймає ProductsNotFound, якщо якихось немає."""
    products = product_repo.get_products_by_ids(db, product_ids, for_update=True)
    if len(products) != len(product_ids):
        found_ids = {p.id for p in products}
        missing = sorted(set(product_ids) - found_ids)
        raise ProductsNotFound(missing)

    return {p.id: p for p in products}


def _build_order_items(
    products_map: dict[int, Product],
    aggregated: dict[int, int],
) -> tuple[list[OrderItem], Decimal]:
    """Створює OrderItem та обчислює загальну суму."""
    order_items: list[OrderItem] = []
    total_price = Decimal("0.00")

    for prod_id, qty in aggregated.items():
        product = products_map[prod_id]
        price_snapshot = product.price
        line_total = price_snapshot * qty
        total_price += line_total

        order_items.append(
            OrderItem(
                product_id=prod_id,
                quantity=qty,
                unit_price=price_snapshot,
            )
        )

    return order_items, total_price


def _require_order(db: Session, order_id: int) -> Order:
    """Повертає замовлення або підіймає OrderNotFound."""
    order = order_repo.get_order_by_id(db, order_id)
    if order is None:
        raise OrderNotFound(order_id)
    return order


def get_all_orders(
    db: Session, skip: int = 0, limit: int = 50, client_id: int | None = None
) -> list[Order]:
    """Повертає список замовлень."""
    if client_id is not None:
        return order_repo.get_orders_by_client_id(db, client_id, skip=skip, limit=limit)
    return order_repo.get_all_orders(db, skip=skip, limit=limit)


def create_new_order(db: Session, order_data: OrderCreate) -> Order:
    """Створює замовлення з валідацією та фіксацією цін."""
    # ── 1. Перевірка клієнта (з блокуванням рядка) ──────────────────────
    _validate_client(db, order_data.client_id, for_update=True)

    # ── 2. Агрегація дублікатів ─────────────────────────────────────────
    aggregated = _aggregate_items(order_data)

    # ── 3. Перевірка товарів ────────────────────────────────────────────
    products_map = _validate_products(db, list(aggregated.keys()))

    # ── 4. Розрахунок ───────────────────────────────────────────────────
    order_items, total_price = _build_order_items(products_map, aggregated)

    # ── 5. Збереження ───────────────────────────────────────────────────
    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
        items=order_items,
    )

    order_repo.save_order(db, order)
    return order


def update_existing_order(db: Session, order_id: int, order_data: OrderUpdate) -> Order:
    """Оновлює замовлення. Підтримує зміну клієнта та/або складу товарів."""
    order = _require_order(db, order_id)

    if order_data.client_id is not None:
        _validate_client(db, order_data.client_id)
        order.client_id = order_data.client_id

    if order_data.items is not None:
        aggregated = _aggregate_items(order_data)
        products_map = _validate_products(db, list(aggregated.keys()))
        order_items, total_price = _build_order_items(products_map, aggregated)

        # Замінюємо старі items на нові
        order.items.clear()
        for item in order_items:
            order.items.append(item)
        order.total_price = total_price

    order_repo.save_order(db, order)
    return order


def delete_existing_order(db: Session, order_id: int) -> None:
    """Видаляє замовлення. Підіймає OrderNotFound, якщо замовлення відсутнє."""
    order = _require_order(db, order_id)
    order_repo.delete_order(db, order)
