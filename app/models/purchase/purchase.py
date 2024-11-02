from sqlalchemy import Column, Integer, String, DateTime, Float, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base
from datetime import datetime


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True)
    purchase_number = Column(String, nullable=False)
    reference_number = Column(String, nullable=True)
    description = Column(String, nullable=True)
    date = Column(DateTime, default=datetime.utcnow, nullable=False)

    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    supplier = relationship("Supplier", backref="purchases")

    purchased_by = Column(Integer, ForeignKey("employees.id"), nullable=True)
    employee = relationship("Employee", backref="purchases")

    reference_id = Column(Integer, nullable=False)
    purchase_details = relationship("PurchaseDetail", back_populates="purchase")

    def __repr__(self):
        return f"<Purchase(id={self.id}, purchase_number='{self.purchase_number}', date={self.date})>"


class PurchaseDetail(Base):
    __tablename__ = "purchase_details"

    id = Column(Integer, primary_key=True)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sub_total = Column(Numeric(10, 2), nullable=False)
    item_discount = Column(Numeric(10, 2), nullable=True)

    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", backref="purchase_details")

    purchase_id = Column(Integer, ForeignKey("purchases.id"), nullable=False)
    purchase = relationship("Purchase", back_populates="purchase_details")

    def __repr__(self):
        return f"<PurchaseDetail(id={self.id}, quantity={self.quantity}, unit_price={self.unit_price})>"
