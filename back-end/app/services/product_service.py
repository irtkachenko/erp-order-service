import secrets
import logging

from sqlalchemy.orm import Session

from app.schemas import ProductCreate, ProductUpdate
from app.repositories import product_repo
from app.models import Product
from app.exceptions import ProductNotFound, ProductConflict
from app.common.cache import products_cache

logger = logging.getLogger(__name__)

MAX_SKU_RETRIES = 5


def _generate_sku() -> str:
    random_part = secrets.token_hex(4).upper()
    return f"PRD-{random_part[:4]}-{random_part[4:]}"


def _require_product(db: Session, product_id: int) -> Product:
    """Повертає товар або підіймає ProductNotFound."""
    product = product_repo.get_product_by_id(db, product_id)
    if product is None:
        raise ProductNotFound(product_id)
    return product


def get_product_by_id(db: Session, product_id: int) -> Product:
    """Повертає товар за id. Підіймає ProductNotFound, якщо товар відсутній."""
    return _require_product(db, product_id)


def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> list[Product]:
    """Повертає всі товари з кешуванням (TTL 60 с)."""
    cache_key = f"all:{skip}:{limit}"
    if cache_key in products_cache:
        logger.debug("Cache hit for products")
        return products_cache[cache_key]

    products = product_repo.get_all_products(db, skip=skip, limit=limit)
    products_cache[cache_key] = products
    return products


def create_new_product(db: Session, schema: ProductCreate) -> Product:
    """Створює товар з генерацією SKU та retry при колізії.

    Перед створенням перевіряє унікальність SKU через SELECT,
    щоб уникнути помилки дубліката на рівні БД.
    """
    for _ in range(MAX_SKU_RETRIES):
        sku = _generate_sku()

        # Перевіряємо унікальність SKU заздалегідь — без тригеру помилки БД
        if not product_repo.get_product_by_sku(db, sku):
            product = Product(**schema.model_dump(), sku=sku)
            product_repo.create_product(db, product)
            products_cache.clear()
            return product

        logger.warning("SKU collision (%s), retrying…", sku)

    raise ProductConflict("Failed to generate a unique SKU. Please try again.")


def update_existing_product(db: Session, product_id: int, schema: ProductUpdate) -> Product:
    """Оновлює товар. Підіймає ProductNotFound, якщо товар відсутній."""
    product = _require_product(db, product_id)
    data = schema.model_dump(exclude_unset=True)
    product_repo.update_product(db, product, data)
    products_cache.clear()
    return product


def delete_existing_product(db: Session, product_id: int) -> None:
    """Видаляє товар. Підіймає ProductNotFound, якщо товар відсутній."""
    product = _require_product(db, product_id)
    product_repo.delete_product(db, product)
    products_cache.clear()
