from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.database import Base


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
    customer = relationship("Customer", backref="sales")  # Relationship
    sales_returns = relationship("SalesReturn", back_populates="sales")
