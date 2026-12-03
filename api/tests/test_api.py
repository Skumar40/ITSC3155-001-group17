from datetime import date, timedelta
from decimal import Decimal

import pytest


def create(client, path, data):
    result = client.post(f"/{path}/", json=data)
    assert result.status_code in (200, 201), result.text
    return result.json()


@pytest.fixture
def records(client):
    customer = create(client, "customers", {
        "name": "Guest", "phone": "555-0100", "address": "1 Main St",
    })
    sandwich = create(client, "sandwiches", {
        "sandwich_name": "Club", "price": "8.00", "category": "Kids", "calories": 400,
    })
    resource = create(client, "resources", {"item": "Bread", "amount": 100, "unit": "slices"})
    promo = create(client, "promotions", {"code": "SAVE25", "discount_percent": "25.00"})
    order = create(client, "orders", {
        "customer_name": "Guest", "customer_id": customer["id"], "promo_code": "SAVE25",
        "order_type": "delivery", "items": [{"sandwich_id": sandwich["id"], "amount": 2}],
    })
    return dict(customer=customer, sandwich=sandwich, resource=resource, promo=promo, order=order)


@pytest.mark.parametrize("table,key,patch", [
    ("customers", "customer", {"name": "Updated Guest"}),
    ("sandwiches", "sandwich", {"category": "Vegetarian"}),
    ("resources", "resource", {"amount": 80}),
    ("promotions", "promo", {"description": "New description"}),
    ("orders", "order", {"status": "ready"}),
])
def test_existing_records_crud(client, records, table, key, patch):
    item_id = records[key]["id"]
    assert client.get(f"/{table}/").status_code == 200
    assert client.get(f"/{table}/{item_id}").status_code == 200
    result = client.put(f"/{table}/{item_id}", json=patch)
    assert result.status_code == 200, result.text
    for field, value in patch.items():
        assert result.json()[field] == value
    assert client.get(f"/{table}/99999").status_code == 404


@pytest.mark.parametrize("table", ["recipes", "payments", "reviews", "orderdetails"])
def test_child_crud(client, records, table):
    data = {
        "recipes": {"sandwich_id": records["sandwich"]["id"], "resource_id": records["resource"]["id"], "amount": 2},
        "payments": {"order_id": records["order"]["id"], "amount": "12.00", "payment_method": "cash"},
        "reviews": {"customer_id": records["customer"]["id"], "sandwich_id": records["sandwich"]["id"], "rating": 5},
        "orderdetails": {"order_id": records["order"]["id"], "sandwich_id": records["sandwich"]["id"], "amount": 1},
    }[table]
    item = create(client, table, data)
    assert client.get(f"/{table}/").status_code == 200
    assert client.get(f"/{table}/{item['id']}").status_code == 200
    patch = {"recipes": {"amount": 3}, "payments": {"transaction_status": "paid"},
             "reviews": {"rating": 4}, "orderdetails": {"amount": 3}}[table]
    result = client.put(f"/{table}/{item['id']}", json=patch)
    assert result.status_code == 200, result.text
    for key, value in patch.items():
        assert result.json()[key] == value
    result = client.delete(f"/{table}/{item['id']}")
    assert result.status_code == 204, result.text
    assert client.get(f"/{table}/{item['id']}").status_code == 404


def test_checkout_tracking_filters_and_sales(client, records):
    order = records["order"]
    assert Decimal(order["total_price"]) == Decimal("12.00")
    assert order["status"] == "pending"
    assert order["order_details"][0]["unit_price"] == "8.00"
    assert client.get("/sandwiches/?category=kIDS").json()[0]["id"] == records["sandwich"]["id"]
    assert client.get("/orders/?status=ready").json() == []
    assert client.put(f"/orders/{order['id']}", json={"status": "ready"}).status_code == 200
    tracked = client.get(f"/orders/track/{order['tracking_number']}").json()
    assert tracked["status"] == "ready"
    assert client.get("/orders/track/missing").status_code == 404
    assert client.get("/orders/?status=ready").json()[0]["id"] == order["id"]
    sales = client.get("/analytics/sales").json()
    assert sales["total_orders"] == 1
    assert Decimal(str(sales["revenue"])) == Decimal("12.00")
    assert sales["top_sandwiches"][0]["quantity"] == 2


def test_item_totals_and_move(client, records):
    order = records["order"]
    detail = order["order_details"][0]
    changed = client.put(f"/orderdetails/{detail['id']}", json={"amount": 3})
    assert changed.status_code == 200, changed.text
    assert Decimal(client.get(f"/orders/{order['id']}").json()["total_price"]) == Decimal("18.00")
    second = create(client, "orders", {"customer_name": "Other"})
    moved = client.put(f"/orderdetails/{detail['id']}", json={"order_id": second["id"]})
    assert moved.status_code == 200, moved.text
    assert Decimal(client.get(f"/orders/{order['id']}").json()["total_price"]) == 0
    assert Decimal(client.get(f"/orders/{second['id']}").json()["total_price"]) == 24
    assert client.delete(f"/orderdetails/{detail['id']}").status_code == 204
    assert Decimal(client.get(f"/orders/{second['id']}").json()["total_price"]) == 0


def test_guests_promos_and_validation(client, records):
    result = client.post("/customers/guest", json={"name": "Walk-in", "phone": "555", "address": "2 Main"})
    assert result.status_code == 201, result.text
    assert result.json()["email"] is None
    assert client.post("/customers/guest", json={"name": "Missing"}).status_code == 422
    expired = create(client, "promotions", {
        "code": "OLD", "discount_percent": 10,
        "expiration_date": str(date.today() - timedelta(days=1)),
    })
    assert client.get("/promotions/validate/OLD").status_code == 400
    assert client.get("/promotions/validate/missing").status_code == 404
    assert client.get("/promotions/validate/SAVE25").status_code == 200
    assert client.post("/orders/", json={"customer_name": "Guest", "promo_code": "OLD"}).status_code == 400
    assert client.post("/orders/", json={"customer_name": "Guest", "order_type": "delivery"}).status_code == 400
    assert client.post("/reviews/", json={
        "customer_id": records["customer"]["id"], "sandwich_id": records["sandwich"]["id"], "rating": 9,
    }).status_code == 422
    assert client.put(f"/orders/{records['order']['id']}", json={"status": "unknown"}).status_code == 422
    assert client.put(f"/payments/99999", json={}).status_code == 404


def test_foreign_keys_duplicates_and_recovery(client, records):
    result = client.post("/payments/", json={"order_id": 99999, "amount": 1, "payment_method": "cash"})
    assert result.status_code == 400, result.text
    duplicate = client.post("/promotions/", json={"code": "SAVE25", "discount_percent": 10})
    assert duplicate.status_code == 400, duplicate.text
    assert client.delete(f"/customers/{records['customer']['id']}").status_code == 400
    assert client.get("/customers/").status_code == 200
    create(client, "payments", {"order_id": records["order"]["id"], "amount": 12, "payment_method": "cash"})


@pytest.mark.parametrize("table,data", [
    ("customers", {"name": "Delete", "email": "delete@example.test"}),
    ("sandwiches", {"sandwich_name": "Delete", "price": 2}),
    ("resources", {"item": "Delete", "amount": 0}),
    ("promotions", {"code": "DELETE", "discount_percent": 10}),
    ("orders", {"customer_name": "Delete"}),
])
def test_delete_unreferenced_records(client, table, data):
    item = create(client, table, data)
    assert client.delete(f"/{table}/{item['id']}").status_code == 204
    assert client.delete(f"/{table}/{item['id']}").status_code == 404


def test_openapi_and_swagger(client):
    assert client.get("/docs").status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    for table in ("customers", "sandwiches", "resources", "recipes", "orders", "orderdetails", "payments", "promotions", "reviews"):
        assert {"get", "post"} <= set(paths[f"/{table}/"])
        assert {"get", "put", "delete"} <= set(paths[f"/{table}/{{item_id}}"])


def test_partial_updates_reject_null_required_fields(client, records):
    recipe = create(client, "recipes", {
        "sandwich_id": records["sandwich"]["id"],
        "resource_id": records["resource"]["id"], "amount": 2,
    })
    for path, patch in [
        (f"/sandwiches/{records['sandwich']['id']}", {"sandwich_name": None}),
        (f"/recipes/{recipe['id']}", {"sandwich_id": None}),
        (f"/recipes/{recipe['id']}", {"resource_id": None}),
        (f"/customers/{records['customer']['id']}", {"name": None}),
        (f"/orders/{records['order']['id']}", {"status": None}),
    ]:
        result = client.put(path, json=patch)
        assert result.status_code == 422, result.text
    assert client.get("/recipes/").json()[0]["sandwich_id"] == records["sandwich"]["id"]


def test_price_snapshot_promotion_changes_and_cancelled_sales(client, records):
    order = records["order"]
    sandwich = records["sandwich"]
    assert client.put(f"/sandwiches/{sandwich['id']}", json={"price": "9.00"}).status_code == 200
    result = client.put(f"/orders/{order['id']}", json={"promotion_id": None})
    assert result.status_code == 200, result.text
    assert Decimal(result.json()["total_price"]) == 16
    assert result.json()["order_details"][0]["unit_price"] == "8.00"
    payment = create(client, "payments", {
        "order_id": order["id"], "amount": 16, "payment_method": "card",
        "transaction_status": "paid", "provider": "demo", "reference": "test-ref", "last_four": "1234",
    })
    assert payment["last_four"] == "1234"
    assert Decimal(str(client.get("/analytics/sales").json()["payments_received"])) == 16
    assert client.put(f"/orders/{order['id']}", json={"status": "cancelled"}).status_code == 200
    report = client.get("/analytics/sales").json()
    assert Decimal(str(report["revenue"])) == 0
    assert report["top_sandwiches"] == []


@pytest.mark.parametrize("path,data", [
    ("resources", {"item": "Negative", "amount": -1}),
    ("sandwiches", {"sandwich_name": "Negative", "price": -1}),
    ("promotions", {"code": "TOOMUCH", "discount_percent": 101}),
    ("payments", {"order_id": 1, "amount": 1, "payment_method": "card", "last_four": "12345"}),
])
def test_invalid_values(client, path, data):
    assert client.post(f"/{path}/", json=data).status_code == 422
