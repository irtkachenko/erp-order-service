from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.repositories import product_repo
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
def list_products(
    skip:  int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db:    Session = Depends(get_db),
):
    products = product_repo.get_all_products(db, skip=skip, limit=limit)
    return [ProductResponse.model_validate(p) for p in products]


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(schema: ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_new_product(db, schema)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    schema:     ProductUpdate,
    db:         Session = Depends(get_db),
):
    product = product_repo.get_product_by_id(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product with id={product_id} not found")
    return product_service.update_product(db, product, schema)


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    db:         Session = Depends(get_db),
):
    product = product_repo.get_product_by_id(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product with id={product_id} not found")
    try:
        product_repo.delete_product(db, product)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete product that is referenced by existing orders.",
        )
