import secrets
import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.repositories import product_repo
from app.models import Product

logger = logging.getLogger(__name__)

MAX_SKU_RETRIES = 5


def _generate_sku() -> str:
    random_part = secrets.token_hex(4).upper()
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def create_new_product(db: Session, schema: ProductCreate) -> ProductResponse:
    # Business logic: generate a unique SKU with retry on collision
    for attempt in range(5):
        sku     = _generate_sku()
        product = Product(**schema.model_dump(), sku=sku)
        try:
            saved = product_repo.create_product(db, product)
            return ProductResponse.model_validate(saved)
        except IntegrityError:
            db.rollback()
            if attempt == 4:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to generate a unique SKU. Please try again.",
                )


def update_product(db: Session, product: Product, schema: ProductUpdate) -> ProductResponse:
    data = schema.model_dump(exclude_unset=True)
    updated = product_repo.update_product(db, product, data)
    return ProductResponse.model_validate(updated)