from decimal import Decimal

from sqlalchemy import func

from ..models.orders import Order
from ..models.order_details import OrderDetail
from ..models.payments import Payment
from ..models.sandwiches import Sandwich


def sales(db):
    orders = db.query(Order).all()
    active = [order for order in orders if order.status != "cancelled"]
    top = (
        db.query(
            Sandwich.id, Sandwich.sandwich_name,
            func.sum(OrderDetail.amount).label("quantity"),
        )
        .join(OrderDetail, OrderDetail.sandwich_id == Sandwich.id)
        .join(Order, Order.id == OrderDetail.order_id)
        .filter(Order.status != "cancelled")
        .group_by(Sandwich.id, Sandwich.sandwich_name)
        .order_by(func.sum(OrderDetail.amount).desc(), Sandwich.id)
        .all()
    )
    paid = db.query(func.sum(Payment.amount)).filter(
        Payment.transaction_status == "paid"
    ).scalar() or Decimal("0")
    return {
        "total_orders": len(orders),
        "revenue": sum((order.total_price for order in active), Decimal("0")),
        "payments_received": paid,
        "orders_by_status": {
            status: sum(order.status == status for order in orders)
            for status in ("pending", "preparing", "ready", "completed", "cancelled")
        },
        "orders_by_type": {
            kind: sum(order.order_type == kind for order in orders)
            for kind in ("takeout", "delivery")
        },
        "top_sandwiches": [
            {"sandwich_id": row.id, "sandwich_name": row.sandwich_name, "quantity": row.quantity}
            for row in top
        ],
    }
