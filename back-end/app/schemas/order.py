from decimal import Decimal
from pydantic import BaseModel, Field, AliasPath, ConfigDict, field_serializer


class OrderItemCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity:   int = Field(1, ge=1, le=999)


class OrderUpdate(BaseModel):
    client_id: int | None             = Field(None, gt=0)
    items:     list[OrderItemCreate] | None = Field(None, min_length=1)


class OrderCreate(BaseModel):
    client_id: int                    = Field(..., gt=0)
    items:     list[OrderItemCreate]  = Field(..., min_length=1)


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    name:       str = Field(validation_alias=AliasPath("product", "name"))
    quantity:   int
    unit_price: Decimal

    @field_serializer("unit_price")
    def serialize_decimal(self, v: Decimal, _info) -> str:
        return str(v)


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:          int
    client_id:   int
    total_price: Decimal
    items:       list[OrderItemResponse] = []

    @field_serializer("total_price")
    def serialize_decimal(self, v: Decimal, _info) -> str:
        return str(v)
