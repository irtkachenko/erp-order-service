from sqlalchemy.orm import Session
from app.models import Order


def get_all_orders(db: Session) -> list[Order]:
    return db.query(Order).all()


def save_order(db: Session, order: Order) -> Order:
    db.add(order)
    db.flush()
    db.refresh(order)
    return order


def get_orders_by_client_id(db: Session, client_id: int) -> list[Order]:
    return (
        db.query(Order)
        .filter(Order.client_id == client_id)
        .all()
    )