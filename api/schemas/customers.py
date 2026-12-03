from pydantic import BaseModel, ConfigDict, Field


class CustomerBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str | None = Field(default=None, min_length=1, max_length=254)
    phone: str | None = Field(default=None, min_length=1, max_length=30)
    address: str | None = Field(default=None, min_length=1, max_length=300)


class CustomerCreate(CustomerBase):
    pass


class GuestCreate(CustomerBase):
    phone: str = Field(min_length=1, max_length=30)
    address: str = Field(min_length=1, max_length=300)


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: str | None = Field(default=None, min_length=1, max_length=254)
    phone: str | None = Field(default=None, min_length=1, max_length=30)
    address: str | None = Field(default=None, min_length=1, max_length=300)


class Customer(CustomerBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
