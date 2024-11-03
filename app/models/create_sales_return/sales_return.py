# from datetime import datetime
# from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, DECIMAL
# from sqlalchemy.orm import relationship
# from app.models.customers.customers import Customer
# from app.models.employees.employees import Employee
# from app.models.sales.sales import Sale
# from app.models.products.products import Product
# from sqlalchemy.ext.declarative import declarative_base
#
# Base = declarative_base
#
# class SalesReturn(Base):
#     __tablename__ = 'sales_return'
#
#     id = Column(Integer, primary_key=True)
#     return_number = Column(String, nullable=False, unique=True)
#     reference_number = Column(String)
#     return_date = Column(DateTime, default=datetime.utcnow, nullable=False)
#     reason = Column(String)
#     customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
#     customer = relationship(Customer, back_populates="sales_returns")  # The customer making the return
#     processed_by = Column(Integer, ForeignKey('employees.id'), nullable=False)
#     employee = relationship(Employee, back_populates="sales_returns")
#     original_sale_id = Column(Integer, ForeignKey('sale.id'), nullable=False)
#     sale = relationship(Sale, back_populates="sales_returns")
#
#     #Relationship
#     sales_return_details = relationship("SalesReturnDetail", back_populates="sales_return")