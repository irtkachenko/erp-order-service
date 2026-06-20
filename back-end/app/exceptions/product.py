from .base import NotFoundError, ConflictError


class ProductNotFound(NotFoundError):
    """Single product not found."""
    def __init__(self, product_id: int) -> None:
        super().__init__(f"Product with id={product_id} not found")


class ProductsNotFound(NotFoundError):
    """Batch of products not found."""
    def __init__(self, product_ids: list[int]) -> None:
        super().__init__(f"Products not found: {product_ids}")


class ProductConflict(ConflictError):
    pass