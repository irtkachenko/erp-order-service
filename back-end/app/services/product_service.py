import secrets
import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ProductCreate, ProductResponse
from app.repositories import product_repo
from app.models import Product

logger = logging.getLogger(__name__)

MAX_SKU_RETRIES = 5


def generate_super_safe_sku() -> str:
    random_part = secrets.token_hex(4).upper()
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def _generate_unique_sku(db: Session) -> str:
    """Generate a unique SKU with retry logic on collision."""
    for attempt in range(1, MAX_SKU_RETRIES + 1):
        sku = generate_super_safe_sku()
        # Check if SKU already exists
        existing = product_repo.get_product_by_sku(db, sku)
        if existing is None:
            return sku
        logger.warning(
            "SKU collision on '%s' (attempt %d/%d). Retrying…",
            sku, attempt, MAX_SKU_RETRIES,
        )

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Failed to generate a unique SKU after multiple attempts.",
    )


def create_new_product(db: Session, schema: ProductCreate) -> ProductResponse:
    # Business logic: generate a unique SKU
    sku = _generate_unique_sku(db)

    product_data = schema.model_dump()
    product_data["sku"] = sku
    product = Product(**product_data)

    try:
        saved_product = product_repo.create_product(db, product)
    except IntegrityError:
        db.rollback()
        logger.exception("Unexpected IntegrityError while creating product.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create product due to a database constraint.",
        )

    return ProductResponse.model_validate(saved_product)