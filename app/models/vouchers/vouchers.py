from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SqlEnum, Numeric
from sqlalchemy.orm import relationship
from app.database.async_database import Base
from enum import Enum

class VoucherType(Enum):
    CASH = "cash"
    CREDIT = "credit"
    DEBIT = "debit"
    GIFT = "gift"

class Voucher(Base):
    __tablename__ = 'vouchers'

    id = Column(Integer, primary_key=True)
    voucher_type = Column(SqlEnum(VoucherType), nullable=False)  # Enum for VoucherType
    voucher_number = Column(String, nullable=False)  # Required voucher number
    reference_number = Column(String, nullable=True)  # Optional reference number
    description = Column(String, nullable=True)  # Optional description
    account_name = Column(String, nullable=True)  # Optional account name

    voucher_details = relationship("VoucherDetail", back_populates="voucher")  # One-to-many relationship

    def __repr__(self):
        return f"<Voucher(id={self.id}, voucher_number='{self.voucher_number}', voucher_type={self.voucher_type})>"

class VoucherDetail(Base):  # Make sure to inherit from Base
    __tablename__ = 'voucher_details'

    id = Column(Integer, primary_key=True)
    account_name = Column(String, nullable=False)  # Required account name
    debit_amount = Column(Numeric(10, 2), nullable=False)  # Required debit amount
    credit_amount = Column(Numeric(10, 2), nullable=False)  # Required credit amount
    note = Column(String, nullable=True)  # Optional note
    voucher_id = Column(Integer, ForeignKey('vouchers.id'), nullable=False)  # Foreign key to Voucher

    voucher = relationship("Voucher", back_populates="voucher_details")  # Back reference to Voucher

    def __repr__(self):
        return f"<VoucherDetail(id={self.id}, account_name='{self.account_name}', debit_amount={self.debit_amount}, credit_amount={self.credit_amount})>"