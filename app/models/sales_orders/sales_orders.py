from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SqlEnum, Float, Numeric
from sqlalchemy.orm import relationship# Adjust import based on your actual location
from enum import Enum
from app.database.database import Base
from app.models.customers.customers import Customer


class SalesOrderStatus(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    ON_THE_WAY = "On The Way"
    COMPLETED = "Completed"
    CANCELED = "Canceled"


class SalesOrder(Base):
    __tablename__ = 'sales_orders'

    id = Column(Integer, primary_key=True)
    sales_order_number = Column(String, nullable=False)  # Sales order number
    reference_number = Column(String, nullable=True)  # Optional reference number
    date = Column(DateTime, nullable=False)  # Date of the sales order
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)  # Foreign key to Customer
    customer = relationship(Customer, back_populates="sales_orders")  # Relationship with Customer
    description = Column(String, nullable=True)  # Optional description
    sales_order_status = Column(SqlEnum(SalesOrderStatus), nullable=False)  # Using enum for status
    sales_order_details = relationship("SalesOrderDetail", back_populates="sales_order", cascade="all, delete-orphan")  # Relationship with SalesOrderDetail
    total_amount = Column(Float, nullable=True, default=0.0)  # New field for total amount

    def __repr__(self):
        return f"<SalesOrder(id={self.id}, sales_order_number='{self.sales_order_number}', date={self.date}, customer_id={self.customer_id})>"


class SalesOrderDetail(Base):
    __tablename__ = 'sales_order_details'

    id = Column(Integer, primary_key=True, index=True)
    sales_order_id = Column(Integer, ForeignKey('sales_orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Float, nullable=False)  # Quantity of the product
    unit_price = Column(Numeric(10, 2), nullable=False)  # Price per unit with precision
    subtotal = Column(Numeric(10, 2), nullable=False)  # Total price minus discount
    item_discount = Column(Numeric(10, 2), nullable=True, default=0)  # Optional discount


    sales_order = relationship("SalesOrder", back_populates="sales_order_details")
    product = relationship("Product", back_populates="sales_order_details")

    def __repr__(self):
        return (
            f"<SalesOrderDetail(id={self.id}, sales_order_id={self.sales_order_id}, "
            f"product_id={self.product_id}, quantity={self.quantity}, "
            f"unit_price={self.unit_price}, subtotal={self.subtotal}, item_discount={self.item_discount})>"
        )