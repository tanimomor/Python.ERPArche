from datetime import datetime
from enum import Enum

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, DECIMAL, Enum as SqlEnum
from sqlalchemy.orm import relationship
from app.models.customers.customers import Customer
from app.models.employees.employees import Employee
from app.models.sales.sales import Sale
from app.models.products.products import Product
# from sqlalchemy.ext.declarative import declarative_base
from app.database.database import Base

# Base = declarative_base

class Status(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    ON_THE_WAY = "On The Way"
    COMPLETED = "Completed"
    CANCELED = "Canceled"

class SalesReturn(Base):
    __tablename__ = 'sales_return'

    id = Column(Integer, primary_key=True)
    return_number = Column(String, nullable=False, unique=True)
    reference_number = Column(String)
    return_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    reason = Column(String)
    status = Column(SqlEnum(Status), nullable=False)  # Using enum for status
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    customer = relationship("Customer", back_populates="sales_returns")  # The customer making the return
    processed_by = Column(Integer, ForeignKey('employees.id'), nullable=True)
    employee = relationship("Employee", back_populates="sales_returns")
    original_sale_id = Column(Integer, ForeignKey('sales.id'), nullable=True)
    sales = relationship("Sale", back_populates="sales_returns")

    #Relationship
    sales_return_details = relationship("SalesReturnDetail", back_populates="sales_return")



class SalesReturnDetail(Base):
    __tablename__ = 'sales_return_detail'

    id = Column(Integer, primary_key=True)
    quantity_returned = Column(Float, nullable=False)
    unit_price = Column(DECIMAL, nullable=False)
    sub_total = Column(DECIMAL, nullable=False)
    item_discount = Column(DECIMAL, nullable=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    product = relationship("Product", back_populates="sales_return_details")
    sales_return_id = Column(Integer, ForeignKey('sales_return.id'), nullable=False)
    sales_return = relationship("Sale", back_populates="sales_return_details")

    sales_return = relationship("SalesReturn", back_populates="sales_return_details")
