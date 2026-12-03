"""Upgrade existing Part 1/2 MySQL tables without removing records."""
from sqlalchemy import inspect
from sqlalchemy.schema import CreateColumn

from ..dependencies.database import Base, engine
from ..models import model_loader


def upgrade():
    if engine.dialect.name != "mysql":
        raise RuntimeError("This upgrade is for MySQL databases.")
    model_loader.index()
    # MySQL DDL auto-commits. Inspect each change so an interrupted upgrade can resume.
    with engine.connect() as connection:
        for table in Base.metadata.sorted_tables:
            existing = {column["name"] for column in inspect(connection).get_columns(table.name)}
            for column in table.columns:
                if column.name in existing:
                    continue
                if column.name == "tracking_number":
                    connection.exec_driver_sql(
                        "ALTER TABLE orders ADD COLUMN tracking_number VARCHAR(36) NULL"
                    )
                else:
                    definition = str(CreateColumn(column).compile(dialect=engine.dialect))
                    connection.exec_driver_sql(f"ALTER TABLE {table.name} ADD COLUMN {definition}")

        connection.exec_driver_sql("ALTER TABLE customers MODIFY email VARCHAR(254) NULL")
        connection.exec_driver_sql(
            "ALTER TABLE orders MODIFY order_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP"
        )
        connection.exec_driver_sql(
            "UPDATE orders SET tracking_number = UUID() WHERE tracking_number IS NULL"
        )
        connection.exec_driver_sql(
            "ALTER TABLE orders MODIFY tracking_number VARCHAR(36) NOT NULL"
        )
        index_names = {index["name"] for index in inspect(connection).get_indexes("orders")}
        if "uq_orders_tracking_number" not in index_names:
            # Fresh tables already have a unique index on the tracking column.
            unique_columns = [
                index["column_names"] for index in inspect(connection).get_indexes("orders")
                if index["unique"]
            ]
            if ["tracking_number"] not in unique_columns:
                connection.exec_driver_sql(
                    "ALTER TABLE orders ADD UNIQUE INDEX uq_orders_tracking_number (tracking_number)"
                )
        for table in Base.metadata.sorted_tables:
            existing_fks = {
                tuple(fk["constrained_columns"])
                for fk in inspect(connection).get_foreign_keys(table.name)
            }
            for fk in table.foreign_keys:
                if (fk.parent.name,) not in existing_fks:
                    connection.exec_driver_sql(
                        f"ALTER TABLE {table.name} ADD FOREIGN KEY ({fk.parent.name}) "
                        f"REFERENCES {fk.column.table.name} ({fk.column.name})"
                    )
        # Backfill prices only for legacy items that have not captured a price.
        connection.exec_driver_sql(
            "UPDATE order_details d JOIN sandwiches s ON s.id = d.sandwich_id "
            "SET d.unit_price = s.price WHERE d.unit_price = 0"
        )
        connection.exec_driver_sql(
            "UPDATE orders o LEFT JOIN "
            "(SELECT order_id, SUM(amount * unit_price) AS subtotal FROM order_details GROUP BY order_id) d "
            "ON d.order_id = o.id LEFT JOIN promotions p ON p.id = o.promotion_id "
            "SET o.total_price = ROUND(COALESCE(d.subtotal, 0) * "
            "(1 - COALESCE(p.discount_percent, 0) / 100), 2)"
        )
        connection.commit()
    print("Database upgraded. Existing records retained.")


if __name__ == "__main__":
    upgrade()
