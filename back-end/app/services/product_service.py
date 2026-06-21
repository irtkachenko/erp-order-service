import secrets
import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.repositories import product_repo
from app.models import Product
from app.exceptions import ProductNotFound, ProductConflict

logger = logging.getLogger(__name__)

MAX_SKU_RETRIES = 5


def _generate_sku() -> str:
    random_part = secrets.token_hex(4).upper()
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> list[ProductResponse]:
    products = product_repo.get_all_products(db, skip=skip, limit=limit)
    return [ProductResponse.model_validate(p) for p in products]


def require_product(db: Session, product_id: int) -> Product:
    """Повертає товар або викликає ProductNotFound."""
    product = product_repo.get_product_by_id(db, product_id)
    if product is None:
        raise ProductNotFound(product_id)
    return product


def create_new_product(db: Session, schema: ProductCreate) -> ProductResponse:
    for _ in range(MAX_SKU_RETRIES):
        sku = _generate_sku()
        product = Product(**schema.model_dump(), sku=sku)
        try:
            saved = product_repo.create_product(db, product)
            db.commit()
            return ProductResponse.model_validate(saved)
        except IntegrityError:
            db.rollback()
            logger.warning("SKU collision, retrying…")
    raise ProductConflict("Failed to generate a unique SKU. Please try again.")


def update_product(db: Session, product: Product, schema: ProductUpdate) -> ProductResponse:
    data = schema.model_dump(exclude_unset=True)
    try:
        updated = product_repo.update_product(db, product, data)
        db.commit()
        return ProductResponse.model_validate(updated)
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Product update failed (id=%d, sku=%s)",
            product.id,
            product.sku,
        )
        raise ProductConflict("Cannot update product: SKU conflict or other integrity error.")


def delete_product(db: Session, product: Product) -> None:
    try:
        product_repo.delete_product(db, product)
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.exception(
            "Product deletion failed (id=%d, name=%s)",
            product.id,
            product.name,
        )
        raise ProductConflict("Cannot delete product that is referenced by existing orders.")