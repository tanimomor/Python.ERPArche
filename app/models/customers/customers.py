from sqlalchemy import Column, Integer, String, ForeignKey, Float, Numeric
from sqlalchemy.orm import relationship

from app.database.database import Base

class Customer(Base):
    __tablename__ = 'customers'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=True)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=True)
    sales_orders = relationship('SalesOrder', back_populates='customer')
    sales_returns = relationship('SalesReturn', back_populates='customer')
    sales_quotations = relationship('SalesQuotation', back_populates='customer')  # Add this line

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', phone_number='{self.phone_number}')>"
