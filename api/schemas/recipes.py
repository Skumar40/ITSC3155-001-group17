from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator
from .resources import Resource
from .sandwiches import Sandwich


class RecipeBase(BaseModel):
    amount: int = Field(gt=0)


class RecipeCreate(RecipeBase):
    sandwich_id: int
    resource_id: int

class RecipeUpdate(BaseModel):
    sandwich_id: Optional[int] = None
    resource_id: Optional[int] = None
    amount: Optional[int] = Field(default=None, gt=0)

    @field_validator("sandwich_id", "resource_id")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")
        return value


class Recipe(RecipeBase):
    id: int
    sandwich_id: int
    resource_id: int
    sandwich: Sandwich = None
    resource: Resource = None

    model_config = ConfigDict(from_attributes=True)
