from enum import Enum
from pydantic import BaseModel, Field, conint, condecimal
from typing import List, Optional
from datetime import datetime

# Enum for Sales Quotation Status
class SalesQuotationStatus(Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"

# Base schema for SalesQuotationDetail
class SalesQuotationDetailBase(BaseModel):
    product_id: int
    quantity: conint(gt=0)  # Quantity must be greater than 0
    unit_price: condecimal(gt=0)  # Unit price must be greater than 0
    item_discount: Optional[condecimal(ge=0)] = Field(default=0)  # Item discount must be non-negative

    class Config:
        from_attributes = True  # Use attributes from ORM models

# Schema for creating a SalesQuotationDetail
class SalesQuotationDetailCreate(SalesQuotationDetailBase):
    pass

# Schema for responding with a SalesQuotationDetail
class SalesQuotationDetailResponse(SalesQuotationDetailBase):
    id: int
    sub_total: condecimal(ge=0)  # Subtotal must be non-negative

    class Config:
        orm_mode = True  # Enable ORM mode for response model

# Base schema for SalesQuotation
class SalesQuotationBase(BaseModel):
    sales_quotation_number: str = Field(..., max_length=50)
    reference_number: Optional[str] = Field(None, max_length=50)
    customer_id: int
    description: Optional[str] = Field(None, max_length=255)

    class Config:
        from_attributes = True  # Use attributes from ORM models

# Schema for creating a SalesQuotation
class SalesQuotationCreate(SalesQuotationBase):
    sales_quotation_details: List[SalesQuotationDetailCreate]

# Schema for responding with a SalesQuotation
class SalesQuotationResponse(SalesQuotationBase):
    id: int
    date: datetime
    sales_quotation_status: SalesQuotationStatus
    sales_quotation_details: List[SalesQuotationDetailResponse]

    class Config:
        orm_mode = True  # Enable ORM mode for response model
