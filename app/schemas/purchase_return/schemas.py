from pydantic import BaseModel, Field, condecimal
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

class PurchaseReturnDetailBase(BaseModel):
    quantity_returned: float
    unit_price: condecimal(max_digits=10, decimal_places=2)
    sub_total: condecimal(max_digits=10, decimal_places=2)
    item_discount: Optional[condecimal(max_digits=10, decimal_places=2)] = None
    product_id: int
    purchase_return_id: int

class PurchaseReturnDetailCreate(PurchaseReturnDetailBase):
    pass

class PurchaseReturnDetailUpdate(PurchaseReturnDetailBase):
    pass

class PurchaseReturnDetailResponse(PurchaseReturnDetailBase):
    id: int

    class Config:
        orm_mode = True

# Base schema for PurchaseReturn
class PurchaseReturnBase(BaseModel):
    return_number: str
    reference_number: Optional[str] = None
    return_date: datetime
    reason: Optional[str] = None
    supplier_id: Optional[int] = None
    processed_by: Optional[int] = None
    original_purchase_id: int

class PurchaseReturnCreate(PurchaseReturnBase):
    purchase_return_details: List[PurchaseReturnDetailCreate]

class PurchaseReturnUpdate(PurchaseReturnBase):
    purchase_return_details: Optional[List[PurchaseReturnDetailUpdate]] = None

class PurchaseReturnResponse(PurchaseReturnBase):
    id: int
    purchase_return_details: List[PurchaseReturnDetailResponse]

    class Config:
        orm_mode = True
