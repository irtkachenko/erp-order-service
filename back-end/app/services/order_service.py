from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas import OrderCreate, OrderResponse, OrderProductItem
from app.repositories import client_repo, product_repo, order_repo
from app.models import Order


def create_new_order(db: Session, order_data: OrderCreate) -> OrderResponse:
    # Step a) Validate client exists
    client = client_repo.get_client_by_id(db, order_data.client_id)
    if client is None:
        raise HTTPException(
            status_code=404,
            detail=f"Client with id={order_data.client_id} not found",
        )

    # Step b) Fetch all products from the list
    products = product_repo.get_products_by_ids(db, order_data.product_ids)
    if len(products) != len(order_data.product_ids):
        missing_ids = set(order_data.product_ids) - {p.id for p in products}
        raise HTTPException(
            status_code=400,
            detail=f"Products not found: {missing_ids}",
        )

    # Step c) Calculate total price
    total_price = sum(p.price for p in products)

    # Step d) Build and save the order
    order = Order(
        client_id=order_data.client_id,
        total_price=total_price,
    )
    order.products = products

    saved_order = order_repo.save_order(db, order)

    # Build response with product details
    return OrderResponse(
        id=saved_order.id,
        client_id=saved_order.client_id,
        total_price=saved_order.total_price,
        products=[
            OrderProductItem(id=p.id, name=p.name, price=p.price)
            for p in saved_order.products
        ],
    )