"""Ієрархія винятків рівня застосунку.

Використання::

    from app.exceptions import ClientNotFound, ProductConflict
"""

from .base import AppError, NotFoundError, ConflictError, BadRequestError
from .client import ClientNotFound, ClientConflict
from .product import ProductNotFound, ProductsNotFound, ProductConflict
from .order import OrderNotFound, InvalidOrder, OrderConflict

__all__ = [
    "AppError",
    "NotFoundError",
    "ConflictError",
    "BadRequestError",
    "ClientNotFound",
    "ClientConflict",
    "ProductNotFound",
    "ProductsNotFound",
    "ProductConflict",
    "OrderNotFound",
    "InvalidOrder",
    "OrderConflict",
]
