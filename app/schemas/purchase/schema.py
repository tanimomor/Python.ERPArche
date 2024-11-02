from pydantic import BaseModel, Field, condecimal
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# Base schema for PurchaseDetail
class PurchaseDetailBase(BaseModel):
    quantity: float
    unit_price: condecimal(max_digits=10, decimal_places=2)
    sub_total: condecimal(max_digits=10, decimal_places=2)
    item_discount: Optional[condecimal(max_digits=10, decimal_places=2)] = None
    product_id: int
    purchase_id: int

class PurchaseDetailCreate(PurchaseDetailBase):
    pass

class PurchaseDetailUpdate(PurchaseDetailBase):
    pass

class PurchaseDetailResponse(PurchaseDetailBase):
    id: int

    class Config:
        orm_mode = True

# Base schema for Purchase
class PurchaseBase(BaseModel):
    purchase_number: str
    reference_number: Optional[str] = None
    description: Optional[str] = None
    date: datetime
    supplier_id: Optional[int] = None
    purchased_by: Optional[int] = None
    reference_id: int

class PurchaseCreate(PurchaseBase):
    purchase_details: List[PurchaseDetailCreate]

class PurchaseUpdate(PurchaseBase):
    purchase_details: Optional[List[PurchaseDetailUpdate]] = None

class PurchaseResponse(PurchaseBase):
    id: int
    purchase_details: List[PurchaseDetailResponse]

    class Config:
        orm_mode = True
