from ..models import orders, reviews, promotions, order_details, payments, sandwiches, recipes, resources
from ..controllers import customers as controller
from ..models import customers as model
import pytest


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_customer(db_session):
    # Create a sample customer
    customer_data = {
        "name": "John Doe",
        "email": "john@example.com"
    }

    customer_object = model.Customer(**customer_data)

    # Call the create function
    created_customer = controller.create(db_session, customer_object)

    # Assertions
    assert created_customer is not None
    assert created_customer.name == "John Doe"
    assert created_customer.email == "john@example.com"


def test_read_all_customers(db_session):
    # Create sample customers
    customer1 = model.Customer(
        name="John Doe",
        email="john@example.com"
    )

    customer2 = model.Customer(
        name="Jane Doe",
        email="jane@example.com"
    )

    # Configure mock database
    db_session.query.return_value.all.return_value = [
        customer1, customer2
    ]

    # Call the read_all function
    customers = controller.read_all(db_session)

    # Assertions
    assert len(customers) == 2
    assert customers[0].name == "John Doe"
    assert customers[1].name == "Jane Doe"