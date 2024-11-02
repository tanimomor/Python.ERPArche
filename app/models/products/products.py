from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import relationship
from app.database.database import Base


class Product(Base):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)  # Primary key
    name = Column(String, nullable=False)  # Required name field
    code = Column(String, nullable=False)  # Required product code
    purchase_price = Column(Numeric(10, 2))  # Purchase price with precision for decimal values
    sale_price = Column(Numeric(10, 2))  # Sale price with precision for decimal values
    sales_order_details = relationship("SalesOrderDetail", back_populates="product")
    sales_quotation_details = relationship("SalesQuotationDetail", back_populates="product")  # Add this line
    sales_return_details = relationship("SalesReturnDetail", back_populates="product")
    sale_details = relationship("SaleDetail", back_populates="product")
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', code='{self.code}')>"
