from sqlalchemy.orm import Session
from app.models import Product
from app.schemas import ProductCreate


def get_all_products(db: Session) -> list[Product]:
    return db.query(Product).all()


def create_product(db: Session, schema: ProductCreate) -> Product:
    product = Product(
        name=schema.name,
        description=schema.description,
        price=schema.price,
    )
    db.add(product)
    db.flush()
    db.refresh(product)
    return product


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    return db.query(Product).filter(Product.id.in_(product_ids)).all()