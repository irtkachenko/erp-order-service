from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ProductCreate, ProductResponse
from app.repositories import product_repo

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    products = product_repo.get_all_products(db)
    return [ProductResponse.model_validate(p) for p in products]


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(schema: ProductCreate, db: Session = Depends(get_db)):
    product = product_repo.create_product(db, schema)
    return ProductResponse.model_validate(product)
