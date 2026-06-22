from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_serializer


class ProductCreate(BaseModel):
    name:        str            = Field(..., min_length=1, max_length=255)
    description: str | None     = Field(None, max_length=500)
    price:       Decimal        = Field(..., gt=0, max_digits=10, decimal_places=2)


class ProductUpdate(BaseModel):
    name:        str | None     = Field(None, min_length=1, max_length=255)
    description: str | None     = Field(None, max_length=500)
    price:       Decimal | None = Field(None, gt=0, max_digits=10, decimal_places=2)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:          int
    sku:         str
    name:        str
    description: str | None = None
    price:       Decimal

    @field_serializer("price")
    def serialize_decimal(self, v: Decimal, _info) -> str:
        return f"{v:.2f}"
