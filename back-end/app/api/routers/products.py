from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.common.pagination import get_pagination
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
def list_products(
    pagination: dict = Depends(get_pagination),
    db: Session = Depends(get_db),
):
    return product_service.get_all_products(db, **pagination)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    return product_service.get_product_by_id(db, product_id)


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(schema: ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_new_product(db, schema)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    schema: ProductUpdate,
    db: Session = Depends(get_db),
):
    return product_service.update_existing_product(db, product_id, schema)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    product_service.delete_existing_product(db, product_id)
