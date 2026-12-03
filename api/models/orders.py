from sqlalchemy import Column, ForeignKey, Integer, String, DATETIME, Numeric, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_name = Column(String(100))
    customer_id = Column(
        Integer, ForeignKey("customers.id", name="fk_orders_customer"), index=True
    )
    promotion_id = Column(
        Integer, ForeignKey("promotions.id", name="fk_orders_promotion"), index=True
    )
    order_date = Column(DATETIME, nullable=False, server_default=func.now())
    description = Column(String(300))

    tracking_number = Column(String(36), unique=True, nullable=False)
    status = Column(String(20), nullable=False, server_default="pending")
    order_type = Column(String(20), nullable=False, server_default="takeout")
    total_price = Column(Numeric(10, 2), nullable=False, server_default="0")

    customer = relationship("Customer", back_populates="orders")
    promotion = relationship("Promotion", back_populates="orders")
    order_details = relationship("OrderDetail", back_populates="order")
    payments = relationship("Payment", back_populates="order")
