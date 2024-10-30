from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Enum, Numeric
from sqlalchemy.types import DECIMAL
from sqlalchemy.orm import relationship
from enum import Enum as PyEnum

from app.database.database import Base


class SalesQuotationStatus(PyEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class SalesQuotation(Base):
    __tablename__ = "sales_quotations"

    id = Column(Integer, primary_key=True, index=True)
    sales_quotation_number = Column(String(50), nullable=False, unique=True, index=True)
    reference_number = Column(String(50), nullable=True)
    date = Column(DateTime, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    description = Column(String(255), nullable=True)
    sales_quotation_status = Column(Enum(SalesQuotationStatus), nullable=False)

    customer = relationship("Customer", back_populates="sales_quotations")
    sales_quotation_details = relationship("SalesQuotationDetail", back_populates="sales_quotation")


class SalesQuotationDetail(Base):
    __tablename__ = "sales_quotation_details"

    id = Column(Integer, primary_key=True, index=True)
    sales_quotation_id = Column(Integer, ForeignKey("sales_quotations.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sub_total = Column(Numeric(10, 2), nullable=False)
    item_discount =  Column(Numeric(10, 2), nullable=True)

    sales_quotation = relationship("SalesQuotation", back_populates="sales_quotation_details")
    product = relationship("Product", back_populates="sales_quotation_details")
