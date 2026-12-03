# Group 17 Restaurant Ordering API

FastAPI and SQLAlchemy API for guest checkout, menu management, takeout and delivery orders, order tracking, payment records, reviews, promotions, and sales reports. MySQL is the application database.

## Setup and run

Use Python 3.10 or later. From the repository root, activate your virtual environment and install the dependencies.

```sh
python -m pip install -r requirements.txt
```

Create the database in MySQL.

```sql
CREATE DATABASE IF NOT EXISTS sandwich_maker_api CHARACTER SET utf8mb4;
```

Set your database password and start the server. Optional settings are `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_DATABASE`. The defaults are localhost, 3306, root, and sandwich_maker_api.

```sh
export MYSQL_PASSWORD='your-local-mysql-password'
python -m uvicorn api.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try the API. Startup creates all nine tables for a fresh database. `DATABASE_URL` can override the connection string.

### Upgrade an existing database

Stop the API, then run the upgrade once before restarting. This command handles existing Part 1 and Part 2 databases, adds the missing columns and foreign keys, retains records, fills tracking numbers, and calculates legacy item prices and totals. It inspects the schema so it can resume after an interruption.

```sh
python -m api.migrations.upgrade
python -m uvicorn api.main:app --reload
```

`api/migrations/part3.sql` is the equivalent manual SQL for a complete, unmodified Part 2 database. Choose one upgrade method. MySQL commits schema changes as they execute.

## Endpoints and sprint traceability

Each CRUD group supports POST and GET on `/`, and GET, PUT, DELETE on `/{item_id}`. PUT accepts partial changes. Create returns 201 for the new groups and customers, and preserves the existing 200 behavior for orders and order details. Missing records return 404. Validation errors return 422. Database constraint failures return 400 and roll back the transaction.

| User story | Endpoint | Purpose |
| --- | --- | --- |
| US1 | `/customers/` CRUD, `POST /customers/guest` | Guest name, phone, address, optional email |
| US2–US3 | `/sandwiches/` CRUD | Menu with price, calories, category. GET accepts case-insensitive `?category=Kids` |
| US2 | `/resources/` CRUD, `/recipes/` CRUD | Ingredient stock, units, and recipe quantities |
| US4, US6–US8 | `/orders/` CRUD | Place orders. GET accepts `?status=pending`. PUT updates status |
| US4 | `/orderdetails/` CRUD | Add, change, move, or remove order items. Price is captured from the menu |
| US6 | `GET /orders/track/{tracking_number}` | Look up an order and its dishes by generated tracking number |
| US5 | `/payments/` CRUD | Store payment method, amount, transaction status, provider, reference, and last four digits |
| US9 | `/reviews/` CRUD | Customer reviews for dishes, rating 1–5 |
| US10–US11 | `/promotions/` CRUD, `GET /promotions/validate/{code}` | Discount codes and optional expiration date |
| US12 | `GET /analytics/sales` | Order count, order value, payments received, status/type counts, top dishes |
| US13–US14 | README and `docs/staff_training.md` | Setup, operation, and demonstration instructions |

### Checkout example

First create a guest customer and menu item. Substitute their IDs below.

```json
{
  "customer_name": "Demo Guest",
  "customer_id": 1,
  "order_type": "delivery",
  "promo_code": "DEMO10",
  "items": [
    {"sandwich_id": 1, "amount": 2}
  ]
}
```

POST this to `/orders/`. The response contains a tracking number, pending status, item prices, and a calculated total. Delivery requires a linked customer with phone and address. Takeout accepts the existing name-only request. Empty orders support the original workflow of adding items through `/orderdetails/` afterward.

Status values are `pending`, `preparing`, `ready`, `completed`, and `cancelled`. Order types are `takeout` and `delivery`. Payments use `pending`, `paid`, `failed`, or `refunded` as transaction status.

A promotion expires after its expiration date. An unknown code returns 404 and an expired code returns 400. Totals are recalculated when order items or the order's promotion change. Item prices retain their captured value when the menu price changes. Referenced parent records must have their child records removed or reassigned before deletion.

Payment endpoints record transactions for the class demonstration. Payment authorization and charging require an external processor integration. Inventory CRUD records stock quantities. Order placement does not decrement stock automatically.

Sales `revenue` is the total value of orders excluding cancelled orders. `payments_received` is the sum of payment records currently marked paid. Top dishes exclude cancelled orders.

## Tests

```sh
python -m pytest -q
```

Tests create a disposable SQLite database, enable foreign keys, and exercise every CRUD group plus checkout, discounts, tracking, filtering, relationships, and totals. Existing controller unit tests are included.

To run the same suite on a disposable MySQL database, set `TEST_DATABASE_URL` to its SQLAlchemy URL. The tests drop and recreate tables in that database.

```sh
TEST_DATABASE_URL='mysql+pymysql://root:password@localhost/group17_test' python -m pytest -q
```

## Demo data

After setting up or upgrading the database, run the seed command. It adds sample rows in all nine tables and prints a demo tracking number. Repeating it preserves existing demo records.

```sh
python -m api.seed
```

The sample menu includes Vegetarian, Spicy, and Kids categories, and `DEMO10` gives a ten-percent discount. See `docs/staff_training.md` for a demonstration sequence.

The repository includes `Sprint_Backlog_Tasks.xlsx`, `Sprint_Review_1.docx`, and `Sprint_Review_2.docx`. The team must confirm meeting history, sprint completion statements, and the final recording before submission. The assignment's linked list of seven staff questions and seven customer questions was unavailable during implementation, so exact coverage against that list still needs review.
