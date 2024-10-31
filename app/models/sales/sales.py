from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ...database.database import Base

from ..employees.employees import Employee

class Sale(Base):
    __tablename__ = 'sales'

    id = Column(Integer, primary_key=True)  # Primary key
    sale_number = Column(String, nullable=False)  # Required sale number
    reference_number = Column(String)  # Optional reference number
    description = Column(String)  # Optional description
    date = Column(DateTime, default=datetime.utcnow, nullable=False)  # Required date with default
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)  # Nullable foreign key for customer
    sale_by = Column(Integer, ForeignKey('employees.id'), nullable=True)  # Nullable foreign key for employee


    # Relationships
    employee = relationship("Employee", back_populates="sales")
    customer = relationship("Customer", back_populates="sale")  # Relationship
    sale_details = relationship("SaleDetail", back_populates="sale", cascade="all, delete-orphan")
    sales_returns = relationship("SalesReturn", back_populates="sales")

    def __repr__(self):
        return f"<Sale(id={self.id}, sale_number={self.sale_number}, customer_id={self.customer_id}, customer_id={self.customer_id})>"
    
