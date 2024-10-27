from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SqlEnum
from sqlalchemy.orm import relationship# Adjust import based on your actual location
from enum import Enum
from app.database.async_database import Base

class SalesOrderStatus(Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"
    CANCELED = "Canceled"


class SalesOrder(Base):
    __tablename__ = 'sales_orders'

    id = Column(Integer, primary_key=True)
    sales_order_number = Column(String, nullable=False)  # Sales order number
    reference_number = Column(String, nullable=True)  # Optional reference number
    date = Column(DateTime, nullable=False)  # Date of the sales order
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)  # Foreign key to Customer
    customer = relationship("Customer", back_populates="sales_orders")  # Relationship with Customer
    description = Column(String, nullable=True)  # Optional description
    sales_order_status = Column(SqlEnum(SalesOrderStatus), nullable=False)  # Using enum for status

    sales_order_details = relationship("SalesOrderDetail", back_populates="sales_order")  # Relationship with SalesOrderDetail

    def __repr__(self):
        return f"<SalesOrder(id={self.id}, sales_order_number='{self.sales_order_number}', date={self.date}, customer_id={self.customer_id})>"
