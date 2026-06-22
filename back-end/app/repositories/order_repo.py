from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload
from app.models import Order, OrderItem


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
    return (
        db.query(Order)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .filter(Order.id == order_id)
        .first()
    )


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


def save_order(db: Session, order: Order) -> Order:
    db.add(order)
    db.flush()
    stmt = (
        select(Order)
        .options(selectinload(Order.items).joinedload(OrderItem.product))
        .where(Order.id == order.id)
    )
    return db.scalars(stmt).first()


def delete_order(db: Session, order: Order) -> None:
    db.delete(order)
    db.flush()