from pydantic import BaseModel, Field, EmailStr


# ──────────────────────────────────────────────
#  Client schemas
# ──────────────────────────────────────────────
class ClientCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr = Field(..., max_length=255)
    phone: str | None = Field(
        None, 
        max_length=50,
        pattern=r"^\+?[1-9]\d{1,14}$" 
    )


class ClientResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str | None = None

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
#  Product schemas
# ──────────────────────────────────────────────
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=500)
    price: float = Field(..., gt=0)


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: str | None = None
    price: float

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
#  Order schemas
# ──────────────────────────────────────────────
class OrderCreate(BaseModel):
    client_id: int = Field(..., gt=0)
    product_ids: list[int] = Field(..., min_length=1)

    # Explicit validation: at least 1 product required
    @classmethod
    def validate_product_ids(cls, v: list[int]) -> list[int]:
        if not v or len(v) < 1:
            raise ValueError("product_ids must contain at least 1 element")
        return v


class OrderProductItem(BaseModel):
    id: int
    name: str
    price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    client_id: int
    total_price: float
    products: list[OrderProductItem] = []

    model_config = {"from_attributes": True}