import logging
from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import OrderCreate
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order, OrderItem, Product
from app.exceptions import (
    ClientNotFound,
    OrderNotFound,
    ProductsNotFound,
    OrderConflict,
)

logger = logging.getLogger(__name__)


def _validate_client(db: Session, client_id: int) -> None:
    """Викликає ClientNotFound, якщо клієнт не існує."""
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)


def _aggregate_items(order_data: OrderCreate) -> dict[int, int]:
    """Агрегує дублікати product_id."""
    aggregated: dict[int, int] = defaultdict(int)
    for item in order_data.items:
        aggregated[item.product_id] += item.quantity
    return dict(aggregated)


def _validate_products(db: Session, product_ids: list[int]) -> dict[int, Product]:
    """Отримує товари за id та викликає ProductsNotFound, якщо якихось не вистачає."""
    products = product_repo.get_products_by_ids(db, product_ids)
    if len(products) != len(product_ids):
        found_ids = {p.id for p in products}
        missing = sorted(set(product_ids) - found_ids)
        raise ProductsNotFound(missing)

    return {p.id: p for p in products}


def _build_order_items(
    products_map: dict[int, Product],
    aggregated: dict[int, int],
) -> tuple[list[OrderItem], Decimal]:
    """Створює ORM-об'єкти OrderItem та обчислює загальну суму."""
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


def get_all_orders(
    db: Session, skip: int = 0, limit: int = 50, client_id: int | None = None
) -> list[Order]:
    """Return orders as SQLAlchemy model instances."""
    if client_id is not None:
        return order_repo.get_orders_by_client_id(db, client_id, skip=skip, limit=limit)
    return order_repo.get_all_orders(db, skip=skip, limit=limit)


def get_client_orders(
    db: Session, client_id: int, skip: int = 0, limit: int = 50
) -> list[Order]:
    """Return orders for a specific client as SQLAlchemy model instances."""
    return get_all_orders(db, skip=skip, limit=limit, client_id=client_id)


def require_order(db: Session, order_id: int) -> Order:
    """Повертає замовлення або викликає OrderNotFound."""
    order = order_repo.get_order_by_id(db, order_id)
    if order is None:
        raise OrderNotFound(order_id)
    return order


def create_new_order(db: Session, order_data: OrderCreate) -> Order:
    """Create a new order with full validation and price snapshotting.

    Returns the SQLAlchemy ``Order`` model (not a response schema).
    The caller (router / ``get_db`` lifecycle) is responsible for committing
    the transaction.
    """
    # ── 1. Перевірка існування клієнта ──────────────────────────────────
    _validate_client(db, order_data.client_id)

    # ── 2. Агрегація дублікатів продуктів ───────────────────────────────
    aggregated = _aggregate_items(order_data)

    # ── 3. Перевірка існування товарів ──────────────────────────────────
    products_map = _validate_products(db, list(aggregated.keys()))

    # ── 4. Збірка рядків замовлення та фінансовий розрахунок ────────────
    order_items, total_price = _build_order_items(products_map, aggregated)

    # ── 5. Збереження замовлення ────────────────────────────────────────
    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
        items=order_items,
    )

    try:
        saved = order_repo.save_order(db, order)
        db.flush()
        return saved
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Order creation failed (client_id=%d)",
            order_data.client_id,
        )
        raise OrderConflict("Не вдалося створити замовлення через помилку цілісності даних.")


def delete_order(db: Session, order: Order) -> None:
    """Delete an order.

    The caller (router / ``get_db`` lifecycle) is responsible for committing.
    """
    try:
        order_repo.delete_order(db, order)
        db.flush()
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Order deletion failed (id=%d)",
            order.id,
        )
        raise OrderConflict("Не вдалося видалити замовлення через наявність пов'язаних даних.")