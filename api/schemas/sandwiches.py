from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SandwichBase(BaseModel):
    sandwich_name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=4, decimal_places=2)
    calories: int = Field(default=0, ge=0)
    category: str = Field(default="Other", min_length=1, max_length=50)


class SandwichCreate(SandwichBase):
    pass


class SandwichUpdate(BaseModel):
    sandwich_name: str | None = Field(default=None, min_length=1, max_length=100)
    price: Decimal | None = Field(default=None, ge=0, max_digits=4, decimal_places=2)
    calories: int | None = Field(default=None, ge=0)
    category: str | None = Field(default=None, min_length=1, max_length=50)


    @field_validator("sandwich_name")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        return value


class Sandwich(SandwichBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
