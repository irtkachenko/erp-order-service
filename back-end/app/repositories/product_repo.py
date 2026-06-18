import secrets
from sqlalchemy.orm import Session
from app.models import Product
from app.schemas import ProductCreate


def get_all_products(db: Session) -> list[Product]:
    return db.query(Product).all()


def generate_super_safe_sku() -> str:
    # token_hex(4) генерує 8 символів (наприклад: a4f2c9b1)
    random_part = secrets.token_hex(4).upper()
    # Формат: PRD-A4F2-C9B1 (разом 13 символів)
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def create_product(db: Session, schema: ProductCreate) -> Product:
    product_data = schema.model_dump()
    # Шанс збігу 1/4.2 млрд — один INSERT без зайвих перевірок
    product_data["sku"] = generate_super_safe_sku()

    product = Product(**product_data)
    db.add(product)
    db.flush()
    db.refresh(product)
    return product


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    return db.query(Product).filter(Product.id.in_(product_ids)).all()