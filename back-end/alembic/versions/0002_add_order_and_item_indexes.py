"""add indexes on order_items.product_id and orders.client_id

Revision ID: 0002_add_order_and_item_indexes
Revises: 0001_initial_schema
Create Date: 2026-06-22
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_add_order_and_item_indexes"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Індекс на order_items.product_id — прискорює JOIN з products та перевірку RESTRICT
    op.create_index(
        op.f("ix_order_items_product_id"),
        "order_items",
        ["product_id"],
        unique=False,
    )

    # Індекс на orders.client_id — прискорює фільтрацію замовлень за клієнтом
    op.create_index(
        op.f("ix_orders_client_id"),
        "orders",
        ["client_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_orders_client_id"), table_name="orders")
    op.drop_index(op.f("ix_order_items_product_id"), table_name="order_items")
