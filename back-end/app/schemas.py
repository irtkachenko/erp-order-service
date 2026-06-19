from decimal import Decimal
from pydantic import BaseModel, Field, EmailStr


# ──────────────────────────────────────────────
#  Client schemas
# ──────────────────────────────────────────────
class ClientCreate(BaseModel):
    name:  str      = Field(..., min_length=1, max_length=255)
    email: EmailStr = Field(..., max_length=255)
    phone: str | None = Field(
        None,
        max_length=50,
        pattern=r"^\+?[1-9]\d{1,14}$",
    )


class ClientUpdate(BaseModel):
    name:  str | None      = Field(None, min_length=1, max_length=255)
    email: EmailStr | None = Field(None, max_length=255)
    phone: str | None      = Field(None, max_length=50, pattern=r"^\+?[1-9]\d{1,14}$")


class ClientResponse(BaseModel):
    id:    int
    name:  str
    email: str
    phone: str | None = None

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
#  Product schemas
# ──────────────────────────────────────────────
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


# ──────────────────────────────────────────────
#  Order schemas
# ──────────────────────────────────────────────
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