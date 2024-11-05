from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, condecimal
from typing import Optional, List
from datetime import datetime

class PurchaseReturnStatus(str, Enum):
    pending = "Pending"
    completed = "Completed"
    canceled = "Canceled"

class PurchaseReturnDetailBase(BaseModel):
    quantity_returned: float
    product_id: int

class PurchaseReturnDetailCreate(PurchaseReturnDetailBase):
    pass

class PurchaseReturnDetailUpdate(PurchaseReturnDetailBase):
    pass

class PurchaseReturnDetailResponse(PurchaseReturnDetailBase):
    id: int
    sub_total: float
    purchase_return_id: int
    unit_price: float
    item_discount: float

    class Config:
        orm_mode = True

# Base schema for PurchaseReturn
class PurchaseReturnBase(BaseModel):
    return_number: str
    reference_number: Optional[str] = None
    reason: Optional[str] = None
    processed_by: Optional[int] = None
    status: Optional[PurchaseReturnStatus] = None
    original_purchase_id: int

class PurchaseReturnCreate(PurchaseReturnBase):
    purchase_return_details: List[PurchaseReturnDetailCreate]

class PurchaseReturnUpdate(PurchaseReturnBase):
    purchase_return_details: Optional[List[PurchaseReturnDetailUpdate]] = None

class PurchaseReturnResponse(PurchaseReturnBase):
    id: int
    supplier_id: Optional[int] = None
    total_amount: condecimal(max_digits=10, decimal_places=2)
    return_date: datetime
    purchase_return_details: List[PurchaseReturnDetailResponse]

    class Config:
        orm_mode = True
