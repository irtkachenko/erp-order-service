from decimal import Decimal
from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity:   int = Field(1, ge=1, le=999)


class OrderCreate(BaseModel):
    client_id: int                  = Field(..., gt=0)
    items:     list[OrderItemCreate] = Field(..., min_length=1)


class OrderItemResponse(BaseModel):
    product_id: int
    name:       str
    quantity:   int
    unit_price: Decimal

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id:          int
    client_id:   int
    total_price: Decimal
    items:       list[OrderItemResponse] = []

    model_config = {"from_attributes": True}