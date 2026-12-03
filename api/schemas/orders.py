from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .order_details import OrderDetail

OrderStatus = Literal["pending", "preparing", "ready", "completed", "cancelled"]
OrderType = Literal["takeout", "delivery"]


class OrderBase(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=300)
    customer_id: int | None = None
    promotion_id: int | None = None
    order_type: OrderType = "takeout"


class CheckoutItem(BaseModel):
    sandwich_id: int
    amount: int = Field(gt=0)


class OrderCreate(OrderBase):
    promo_code: str | None = None
    items: list[CheckoutItem] = Field(default_factory=list)


class OrderUpdate(BaseModel):
    customer_name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=300)
    customer_id: int | None = None
    promotion_id: int | None = None
    order_type: OrderType | None = None
    status: OrderStatus | None = None


class Order(OrderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tracking_number: str
    status: OrderStatus
    total_price: Decimal
    order_date: datetime
    order_details: list[OrderDetail] = Field(default_factory=list)
