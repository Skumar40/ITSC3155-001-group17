from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException

from . import crud
from .promotions import validate_code, validate_promotion
from ..models.customers import Customer
from ..models.orders import Order
from ..models.order_details import OrderDetail
from ..models.promotions import Promotion
from ..models.sandwiches import Sandwich


def check_delivery(db, order):
    if order.order_type == "delivery":
        customer = crud.read_one(db, Customer, order.customer_id) if order.customer_id else None
        if customer is None or not customer.phone or not customer.address:
            raise HTTPException(status_code=400, detail="Delivery requires a customer with phone and address.")


def recalculate(order):
    subtotal = sum(
        (Decimal(detail.unit_price) * detail.amount for detail in order.order_details),
        Decimal("0"),
    )
    discount = Decimal(order.promotion.discount_percent) if order.promotion else Decimal("0")
    order.total_price = (subtotal * (1 - discount / 100)).quantize(Decimal("0.01"))


def create(db, request):
    order = Order(
        customer_name=request.customer_name,
        description=request.description,
        customer_id=request.customer_id,
        promotion_id=request.promotion_id,
        order_type=getattr(request, "order_type", None) or "takeout",
        tracking_number=str(uuid4()),
        status="pending",
    )
    promo_code = getattr(request, "promo_code", None)
    if promo_code:
        promotion = validate_code(db, promo_code)
        if order.promotion_id and order.promotion_id != promotion.id:
            raise HTTPException(status_code=400, detail="Promotion ID and code do not match.")
        order.promotion = promotion
    elif order.promotion_id:
        order.promotion = validate_promotion(crud.read_one(db, Promotion, order.promotion_id))
    check_delivery(db, order)
    for item in getattr(request, "items", []):
        sandwich = crud.read_one(db, Sandwich, item.sandwich_id)
        order.order_details.append(OrderDetail(
            sandwich_id=sandwich.id, amount=item.amount, unit_price=sandwich.price,
        ))
    recalculate(order)
    return crud.save(db, order)


def read_all(db, status=None):
    query = db.query(Order)
    if status is not None:
        query = query.filter(Order.status == status)
    return query.order_by(Order.id).all()


def read_one(db, item_id):
    return crud.read_one(db, Order, item_id)


def track(db, tracking_number):
    item = db.query(Order).filter(Order.tracking_number == tracking_number).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Tracking number not found.")
    return item


def update(db, item_id, request):
    order = db.query(Order).filter(Order.id == item_id).with_for_update().first()
    if order is None:
        raise HTTPException(status_code=404, detail="Id not found.")
    data = request.model_dump(exclude_unset=True)
    for name, value in data.items():
        if value is None and (name == "customer_name" or not Order.__table__.columns[name].nullable):
            raise HTTPException(status_code=422, detail=f"{name} cannot be null.")
        setattr(order, name, value)
    if "promotion_id" in data:
        order.promotion = (
            validate_promotion(crud.read_one(db, Promotion, order.promotion_id))
            if order.promotion_id else None
        )
    check_delivery(db, order)
    recalculate(order)
    return crud.save(db, order)


def delete(db, item_id):
    return crud.delete(db, Order, item_id)
