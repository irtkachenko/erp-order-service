from pydantic import BaseModel, Field, EmailStr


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