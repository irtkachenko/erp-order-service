from decimal import Decimal
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name:        str            = Field(..., min_length=1, max_length=255)
    description: str | None     = Field(None, max_length=500)
    price:       Decimal        = Field(..., gt=0, max_digits=10, decimal_places=2)


class ProductUpdate(BaseModel):
    name:        str | None     = Field(None, min_length=1, max_length=255)
    description: str | None     = Field(None, max_length=500)
    price:       Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=2)


class ProductResponse(BaseModel):
    id:          int
    sku:         str
    name:        str
    description: str | None = None
    price:       Decimal

    model_config = {"from_attributes": True}