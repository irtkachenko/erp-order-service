import logging

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy.exc import IntegrityError
from app.models import Order, OrderItem
from app.exceptions import OrderConflict

logger = logging.getLogger(__name__)


def get_all_orders(db: Session, skip: int = 0, limit: int = 50) -> list[Order]:
    stmt = (
        select(Order)
        .options(selectinload(Order.items).joinedload(OrderItem.product))
        .order_by(Order.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def get_order_by_id(db: Session, order_id: int) -> Order | None:
    stmt = (
        select(Order)
        .options(selectinload(Order.items).joinedload(OrderItem.product))
        .where(Order.id == order_id)
    )
    return db.scalar(stmt)


def get_orders_by_client_id(
    db: Session, client_id: int, skip: int = 0, limit: int = 50
) -> list[Order]:
    stmt = (
        select(Order)
        .options(selectinload(Order.items).joinedload(OrderItem.product))
        .where(Order.client_id == client_id)
        .order_by(Order.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def save_order(db: Session, order: Order) -> None:
    """Додає замовлення в сесію та виконує flush."""
    db.add(order)
    try:
        db.flush()
    except IntegrityError as e:
        logger.warning("IntegrityError saving order for client_id=%d: %s", order.client_id, e)
        raise OrderConflict("Не вдалося створити замовлення через помилку цілісності даних.") from e


def delete_order(db: Session, order: Order) -> None:
    """Позначає замовлення на видалення та виконує flush."""
    db.delete(order)
    try:
        db.flush()
    except IntegrityError as e:
        logger.warning("IntegrityError deleting order id=%d: %s", order.id, e)
        raise OrderConflict("Не вдалося видалити замовлення через наявність пов'язаних даних.") from e
