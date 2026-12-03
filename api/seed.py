"""Run with python -m api.seed after starting or migrating the database."""
from datetime import date, timedelta

from .controllers import orders
from .dependencies.database import SessionLocal
from .models import model_loader
from .models.customers import Customer
from .models.promotions import Promotion
from .models.recipes import Recipe
from .models.resources import Resource
from .models.sandwiches import Sandwich
from .models.reviews import Review
from .models.payments import Payment
from .models.orders import Order
from .schemas.orders import OrderCreate


def seed():
    model_loader.index()
    with SessionLocal() as db:
        customer = db.query(Customer).filter(Customer.email == "demo@example.test").first()
        if customer is None:
            customer = Customer(name="Demo Guest", email="demo@example.test",
                                phone="704-555-0100", address="9201 University City Blvd")
            db.add(customer)
        promotion = db.query(Promotion).filter(Promotion.code == "DEMO10").first()
        if promotion is None:
            promotion = Promotion(code="DEMO10", discount_percent=10,
                                  description="Demo discount",
                                  expiration_date=date.today() + timedelta(days=365))
            db.add(promotion)
        bread = db.query(Resource).filter(Resource.item == "Demo bread").first()
        if bread is None:
            bread = Resource(item="Demo bread", amount=100, unit="slices")
            db.add(bread)
        db.flush()
        for name, price, calories, category in (
            ("Demo Garden Club", 8, 380, "Vegetarian"),
            ("Demo Spicy Chicken", 9.5, 540, "Spicy"),
            ("Demo Kids Grilled Cheese", 5, 320, "Kids"),
        ):
            sandwich = db.query(Sandwich).filter(Sandwich.sandwich_name == name).first()
            if sandwich is None:
                sandwich = Sandwich(sandwich_name=name, price=price, calories=calories, category=category)
                db.add(sandwich)
                db.flush()
                db.add(Recipe(sandwich_id=sandwich.id, resource_id=bread.id, amount=2))
        db.commit()
        sandwich = db.query(Sandwich).filter(Sandwich.sandwich_name == "Demo Garden Club").one()
        order = db.query(Order).filter(
            Order.description == "Group 17 demo order"
        ).first()
        if order is None:
            order = orders.create(db, OrderCreate(
                customer_name=customer.name, customer_id=customer.id, order_type="delivery",
                description="Group 17 demo order", promo_code=promotion.code,
                items=[{"sandwich_id": sandwich.id, "amount": 2}],
            ))
        payment = db.query(Payment).filter(
            Payment.order_id == order.id, Payment.reference == "demo-payment"
        ).first()
        if payment is None:
            db.add(Payment(
                order_id=order.id, amount=order.total_price, payment_method="cash",
                transaction_status="paid", reference="demo-payment",
            ))
        review = db.query(Review).filter(
            Review.customer_id == customer.id, Review.sandwich_id == sandwich.id,
            Review.comment == "Demo review",
        ).first()
        if review is None:
            db.add(Review(
                customer_id=customer.id, sandwich_id=sandwich.id, rating=5, comment="Demo review",
            ))
        db.commit()
        print(f"Demo order {order.id}, tracking number {order.tracking_number}")


if __name__ == "__main__":
    seed()
