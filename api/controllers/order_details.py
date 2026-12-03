from fastapi import HTTPException, Response

from . import crud
from .orders import recalculate
from ..models.order_details import OrderDetail
from ..models.orders import Order
from ..models.sandwiches import Sandwich


def lock_order(db, order_id):
    order = db.query(Order).filter(Order.id == order_id).with_for_update().first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


def create(db, request):
    order = lock_order(db, request.order_id)
    sandwich = crud.read_one(db, Sandwich, request.sandwich_id)
    detail = OrderDetail(
        order=order, sandwich_id=sandwich.id, amount=request.amount, unit_price=sandwich.price,
    )
    recalculate(order)
    return crud.save(db, detail)


def read_all(db):
    return crud.read_all(db, OrderDetail)


def read_one(db, item_id):
    return crud.read_one(db, OrderDetail, item_id)


def update(db, item_id, request):
    detail = crud.read_one(db, OrderDetail, item_id)
    data = request.model_dump(exclude_unset=True)
    if any(value is None for value in data.values()):
        raise HTTPException(status_code=422, detail="Order item fields cannot be null.")
    # Lock both orders in a consistent order when moving an item.
    order_ids = sorted({detail.order_id, data.get("order_id", detail.order_id)})
    orders = [lock_order(db, order_id) for order_id in order_ids]
    old_order = detail.order
    if "sandwich_id" in data and data["sandwich_id"] != detail.sandwich_id:
        detail.unit_price = crud.read_one(db, Sandwich, data["sandwich_id"]).price
    for name, value in data.items():
        setattr(detail, name, value)
    if "order_id" in data and detail.order_id != old_order.id:
        detail.order = next(order for order in orders if order.id == detail.order_id)
    for order in orders:
        recalculate(order)
    return crud.save(db, detail)


def delete(db, item_id):
    detail = crud.read_one(db, OrderDetail, item_id)
    order = lock_order(db, detail.order_id)
    order.order_details.remove(detail)
    db.delete(detail)
    recalculate(order)
    crud.save(db, order)
    return Response(status_code=204)
