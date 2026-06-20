import logging
from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import OrderCreate, OrderResponse
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order, OrderItem, Product
from app.exceptions import ClientNotFound, ProductsNotFound, OrderConflict

logger = logging.getLogger(__name__)


def build_order_response(order: Order) -> OrderResponse:
    """Convert an Order ORM object into an OrderResponse schema."""
    return OrderResponse.model_validate(order)


def _validate_client(db: Session, client_id: int) -> None:
    """Raise ClientNotFound if the client does not exist."""
    client = client_repo.get_client_by_id(db, client_id)
    if client is None:
        raise ClientNotFound(client_id)


def _aggregate_items(order_data: OrderCreate) -> dict[int, int]:
    """Aggregate duplicate product_ids.

    Quantity validation is already enforced by the Pydantic schema
    (gt=0), so no explicit check is needed here.
    """
    aggregated: dict[int, int] = defaultdict(int)
    for item in order_data.items:
        aggregated[item.product_id] += item.quantity
    return dict(aggregated)


def _validate_products(db: Session, product_ids: list[int]) -> dict[int, Product]:
    """Fetch products by ids and raise ProductsNotFound if any are missing.

    Returns a mapping {product_id: Product}."""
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
    """Create OrderItem ORM objects and calculate total price."""
    order_items: list[OrderItem] = []
    total_price = Decimal("0.00")

    for prod_id, qty in aggregated.items():
        product = products_map[prod_id]
        # SQLAlchemy Numeric(asdecimal=True) returns Decimal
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


def create_new_order(db: Session, order_data: OrderCreate) -> OrderResponse:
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
        db.commit()
        return build_order_response(saved)
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Order creation failed (client_id=%d)",
            order_data.client_id,
        )
        raise OrderConflict("Не вдалося створити замовлення через помилку цілісності даних.")


def delete_order(db: Session, order: Order) -> None:
    try:
        order_repo.delete_order(db, order)
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Order deletion failed (id=%d)",
            order.id,
        )
        raise OrderConflict("Не вдалося видалити замовлення через наявність пов'язаних даних.")
