# Staff training and demo

Start the server using the README, seed the database, and open http://127.0.0.1:8000/docs. Expand an endpoint, select **Try it out**, enter the request, and select **Execute**.

## Owner

Use Sandwiches to create and update dishes with price, calories, and category. Use Resources for stock amounts and units. Use Recipes to associate a dish with its ingredients and quantities.

Use Promotions to create codes with discount percentage and an optional expiration date. Test a code with GET /promotions/validate/{code}.

Use GET /analytics/sales to inspect order counts, order value, payments received, status/type breakdowns, and top-selling dishes.

## Customer and order desk

1. POST /customers/guest with name, phone, and address. Copy the returned ID.
2. GET /sandwiches/?category=Vegetarian and copy a dish ID.
3. POST /orders/ using the README checkout example with those IDs. DEMO10 is included by the seed command.
4. Copy the tracking number into GET /orders/track/{tracking_number}.
5. POST /payments/ with order_id, amount, payment_method, and transaction_status. Use paid to record a received demo payment.
6. POST /reviews/ with customer_id, sandwich_id, rating from 1 to 5, and an optional comment.

Payment records support the classroom demonstration. Staff enter the result of payment processing in transaction_status.

## Chef

GET /orders/?status=pending shows incoming orders and their dishes. PUT /orders/{item_id} with {"status":"preparing"} when cooking starts, then use ready and completed as appropriate. The tracking response reflects the latest status.

OrderDetails supports individual item changes. The total changes with item quantities, and each item keeps the price captured when it was added.

## Errors and cleanup

A missing ID or tracking number returns 404. Check request fields after a 422. A 400 may indicate a duplicate code/email, an invalid foreign key, an expired promotion, or a record that still has related records. Remove child records before deleting a parent.

## Suggested four-to-five-minute recording

- Introduce the group and restaurant API with all team cameras on.
- Demonstrate guest checkout, menu category filtering, and a delivery order with DEMO10.
- Retrieve the order by tracking number and update its status in the chef view.
- Record a sample payment and review, then show the sales report.
- Briefly discuss relationship handling, captured item prices, tests, and what the group learned.

The group records and uploads the presentation after rehearsing. Review sprint documents against the team's actual work and meeting history before submitting.
