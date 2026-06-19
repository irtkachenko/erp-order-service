from sqlalchemy.orm import Session, joinedload
from app.models import Order, OrderItem


def get_all_orders(db: Session) -> list[Order]:
    return (
        db.query(Order)
        .options(
            joinedload(Order.order_items).joinedload(OrderItem.product)
        )
        .all()
    )


def save_order(db: Session, order: Order) -> Order:
    db.add(order)
    db.flush()
    return order


def get_orders_by_client_id(db: Session, client_id: int) -> list[Order]:
    return (
        db.query(Order)
        .filter(Order.client_id == client_id)
        .options(
            joinedload(Order.order_items).joinedload(OrderItem.product)
        )
        .all()
    )