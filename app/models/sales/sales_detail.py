from sqlalchemy import Column, Integer, Float, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from app.database.database import Base


class SaleDetail(Base):
    __tablename__ = 'sale_details'

    id = Column(Integer, primary_key=True)
    quantity = Column(Float, nullable=False)  # Quantity of the product sold
    unit_price = Column(Numeric, nullable=False)  # Price per unit of the product
    sub_total = Column(Numeric, nullable=False)  # Total amount for this sale detail
    item_discount = Column(Numeric, nullable=True)  # Optional discount on the item
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)  # Foreign key to the Product
    product = relationship("Product", back_populates="sale_details")  # Relationship with Product
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)  # Foreign key to the Sale
    
    sale = relationship("Sale", back_populates="sale_details")  # Deferred reference to "Sale"

    def __repr__(self):
        return f"<SaleDetail(id={self.id}, quantity={self.quantity}, unit_price={self.unit_price}, sub_total={self.sub_total}, item_discount={self.item_discount})>"
