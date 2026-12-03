from . import (
    analytics, customers, order_details, orders, payments, promotions,
    recipes, resources, reviews, sandwiches,
)


def load_routes(app):
    for module in (
        customers, sandwiches, resources, recipes, orders, order_details,
        payments, promotions, reviews, analytics,
    ):
        app.include_router(module.router)
