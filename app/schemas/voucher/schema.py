from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


# VoucherDetail Schemas

class VoucherDetailBase(BaseModel):
    account_name: str = Field(..., example="Account 123")  # Required account name
    debit_amount: float = Field(..., example=1000.00)      # Required debit amount
    credit_amount: float = Field(..., example=500.00)      # Required credit amount
    note: Optional[str] = Field(None, example="Some optional note")

class VoucherDetailCreate(VoucherDetailBase):
    pass  # No additional fields needed for creation

class VoucherDetailUpdate(VoucherDetailBase):
    id: int  # Include ID for updating specific voucher details
'''
class VoucherDetailResponse(VoucherDetailBase):
    id: int  # ID field for reading details

    class Config:
        orm_mode = True
'''
# Voucher Schemas

class VoucherBase(BaseModel):
    voucher_type: str = Field(..., example="CASH")  # Required voucher type
    voucher_number: str = Field(..., example="VCH12345")        # Required voucher number
    reference_number: Optional[str] = Field(None, example="REF6789")
    description: Optional[str] = Field(None, example="Payment for services")
    account_name: Optional[str] = Field(None, example="Main Account")

class VoucherCreate(VoucherBase):
    voucher_details: List[VoucherDetailCreate]  # List of details for voucher creation

class VoucherUpdate(VoucherBase):
    voucher_details: List[VoucherDetailUpdate]  # List of details for voucher update
'''
class VoucherResponse(VoucherBase):
    id: int
    voucher_details: List[VoucherDetailResponse]  # List of related voucher details

    class Config:
        orm_mode = True
'''

class VoucherDetailResponse(BaseModel):
    id: int
    account_name: str
    debit_amount: float
    credit_amount: float
    note: Optional[str] = None  # Mark note as optional

class VoucherResponse(BaseModel):
    id: int
    voucher_type: str
    voucher_number: str
    reference_number: Optional[str] = None  # Mark reference_number as optional
    description: Optional[str] = None  # Mark description as optional
    account_name: Optional[str] = None  # Mark account_name as optional
    details: List[VoucherDetailResponse]  # List of details

    class Config:
        orm_mode = True  # Enable ORM mode for SQLAlchemy compatibility
