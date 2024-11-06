from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base

class Customer(Base):
    __tablename__ = 'customers'

    id = Column(Integer, primary_key=True)  # Primary key
    name = Column(String, nullable=False)  # Required name
    address = Column(String, nullable=True)  # Optional address
    phone_number = Column(String, nullable=False)  # Required phone number
    email = Column(String, nullable=True)  # Optional email

    sale = relationship("Sale", back_populates="customer")

    #Relationship
    sales_orders = relationship('SalesOrder', back_populates='customer')
    sales_returns = relationship('SalesReturn', back_populates='customer')
    sales_quotations = relationship('SalesQuotation', back_populates='customer')  # Add this line

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', phone_number='{self.phone_number}')>"
