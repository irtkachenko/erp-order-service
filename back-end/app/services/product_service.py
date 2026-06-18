import secrets

from sqlalchemy.orm import Session

from app.schemas import ProductCreate, ProductResponse
from app.repositories import product_repo
from app.models import Product


def generate_super_safe_sku() -> str:
    random_part = secrets.token_hex(4).upper()
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def create_new_product(db: Session, schema: ProductCreate) -> ProductResponse:
    # Business logic: generate a unique SKU
    sku = generate_super_safe_sku()

    product_data = schema.model_dump()
    product_data["sku"] = sku
    product = Product(**product_data)

    saved_product = product_repo.create_product(db, product)
    return ProductResponse.model_validate(saved_product)