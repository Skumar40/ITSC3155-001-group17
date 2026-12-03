from . import orders, order_details, customers
from . import payments, reviews


def load_routes(app):
    app.include_router(payments.router)
    app.include_router(reviews.router)
    app.include_router(orders.router)
    app.include_router(order_details.router)
    app.include_router(customers.router)