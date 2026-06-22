from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models import Product
from app.exceptions import ProductConflict


def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> list[Product]:
    return db.query(Product).order_by(Product.id.asc()).offset(skip).limit(limit).all()


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def get_product_by_sku(db: Session, sku: str) -> Product | None:
    """Повертає товар за SKU або None."""
    return db.query(Product).filter(Product.sku == sku).first()


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    return db.query(Product).filter(Product.id.in_(product_ids)).all()


def create_product(db: Session, product: Product) -> None:
    """Додає товар в сесію та виконує flush."""
    db.add(product)
    try:
        db.flush()
    except IntegrityError as e:
        raise ProductConflict("SKU collision or other integrity error.") from e


def update_product(db: Session, product: Product, data: dict) -> None:
    """Оновлює поля товару та виконує flush."""
    for field, value in data.items():
        setattr(product, field, value)
    try:
        db.flush()
    except IntegrityError as e:
        raise ProductConflict("Cannot update product: SKU conflict or other integrity error.") from e


def delete_product(db: Session, product: Product) -> None:
    """Позначає товар на видалення та виконує flush."""
    db.delete(product)
    try:
        db.flush()
    except IntegrityError as e:
        raise ProductConflict("Cannot delete product that is referenced by existing orders.") from e
