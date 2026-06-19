from sqlalchemy.orm import Session
from app.models import Product


def get_product_by_sku(db: Session, sku: str) -> Product | None:
    return db.query(Product).filter(Product.sku == sku).first()


def get_all_products(db: Session) -> list[Product]:
    return db.query(Product).all()


def create_product(db: Session, product: Product) -> Product:
    db.add(product)
    db.flush()
    db.refresh(product)
    return product


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    return db.query(Product).filter(Product.id.in_(product_ids)).all()
