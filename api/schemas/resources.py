from pydantic import BaseModel, ConfigDict, Field


class ResourceBase(BaseModel):
    item: str = Field(min_length=1, max_length=100)
    amount: int = Field(ge=0)
    unit: str = Field(default="each", min_length=1, max_length=30)


class ResourceCreate(ResourceBase):
    pass


class ResourceUpdate(BaseModel):
    item: str | None = Field(default=None, min_length=1, max_length=100)
    amount: int | None = Field(default=None, ge=0)
    unit: str | None = Field(default=None, min_length=1, max_length=30)


class Resource(ResourceBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
