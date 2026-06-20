from sqlalchemy.orm import Session
from app.models import Product


def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> list[Product]:
    return db.query(Product).order_by(Product.id.asc()).offset(skip).limit(limit).all()


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    return db.query(Product).filter(Product.id.in_(product_ids)).all()


def create_product(db: Session, product: Product) -> Product:
    db.add(product)
    db.flush()
    db.refresh(product)
    return product


def update_product(db: Session, product: Product, data: dict) -> Product:
    for field, value in data.items():
        setattr(product, field, value)
    db.flush()
    db.refresh(product)
    return product


def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.flush()
