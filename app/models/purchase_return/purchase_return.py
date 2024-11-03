from sqlalchemy import Column, Integer, String, DateTime, Float, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.database import Base

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime

class PurchaseReturn(Base):
    __tablename__ = "purchase_returns"

    id = Column(Integer, primary_key=True)
    return_number = Column(String, nullable=False)
    reference_number = Column(String, nullable=True)
    return_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    reason = Column(String, nullable=True)

    total_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    status = Column(String, nullable=False, default="Pending")

    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    supplier = relationship("Supplier", backref="purchase_returns")

    processed_by = Column(Integer, ForeignKey("employees.id"), nullable=True)
    employee = relationship("Employee", backref="purchase_returns")

    original_purchase_id = Column(Integer, ForeignKey("purchases.id"), nullable=False)
    original_purchase = relationship("Purchase", backref="purchase_returns")

    purchase_return_details = relationship("PurchaseReturnDetail", back_populates="purchase_return")

    def __repr__(self):
        return f"<PurchaseReturn(id={self.id}, return_number='{self.return_number}', return_date={self.return_date}, total_amount={self.total_amount}, status='{self.status}')>"


class PurchaseReturnDetail(Base):
    __tablename__ = "purchase_return_details"

    id = Column(Integer, primary_key=True)
    quantity_returned = Column(Float, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sub_total = Column(Numeric(10, 2), nullable=False)
    item_discount = Column(Numeric(10, 2), nullable=True)

    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", backref="purchase_return_details")

    purchase_return_id = Column(Integer, ForeignKey("purchase_returns.id"), nullable=False)
    purchase_return = relationship("PurchaseReturn", back_populates="purchase_return_details")

    def __repr__(self):
        return f"<PurchaseReturnDetail(id={self.id}, quantity_returned={self.quantity_returned}, unit_price={self.unit_price})>"
