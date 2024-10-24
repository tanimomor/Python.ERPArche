from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.customers.customers import Customer
from app.models.employees.employees import Employee
from app.models.sales.sales_detail import SaleDetail


class Sale:
    __tablename__ = 'sales'

    id = Column(Integer, primary_key=True)  # Primary key
    sale_number = Column(String, nullable=False)  # Required sale number
    reference_number = Column(String)  # Optional reference number
    description = Column(String)  # Optional description
    date = Column(DateTime, default=datetime.utcnow, nullable=False)  # Required date with default
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)  # Nullable foreign key for customer
    sale_by = Column(Integer, ForeignKey('employees.id'), nullable=True)  # Nullable foreign key for employee

    # Relationships
    customer = relationship(Customer, backref="sales")  # Relationship with Customer
    employee = relationship(Employee, backref="sales")  # Relationship with Employee
    sale_details = relationship(SaleDetail, back_populates="sale")  # One-to-many relationship with SaleDetail

    def __repr__(self):
        return f"<Sale(id={self.id}, sale_number='{self.sale_number}', date={self.date})>"
