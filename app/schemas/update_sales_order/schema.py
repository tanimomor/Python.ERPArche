# schemas.py
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
from datetime import datetime
from decimal import Decimal

class SalesOrderStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    ON_THE_WAY = "ON_THE_WAY"
    COMPLETED = "COMPLETED"
    CANCELED = "CANCELED"

class SalesOrderDetailBase(BaseModel):
    product_id: int
    quantity: float
    unit_price: float
    subtotal: float
    item_discount: Optional[float] = 0  # Optional discount with default value

class SalesOrderDetailCreate(SalesOrderDetailBase):

    class Config:
        orm_mode = True


class SalesOrderDetailUpdate(SalesOrderDetailBase):
    pass

class SalesOrderBase(BaseModel):
    sales_order_number: str
    reference_number: Optional[str] = None
    date: datetime
    customer_id: int
    description: Optional[str] = None
    sales_order_status: SalesOrderStatus
    sales_order_details: list[SalesOrderDetailCreate]

class SalesOrderCreate(SalesOrderBase):
    pass

class SalesOrderUpdate(SalesOrderBase):
    class Config:
        orm_mode = True


class SalesOrderDetailResponse(BaseModel):
    id: int
    sales_order_id: int
    product_id: int
    quantity: float
    unit_price: Decimal
    subtotal: Decimal
    item_discount: Optional[Decimal] = 0

    class Config:
        orm_mode = True

class SalesOrderResponseStatus(str, Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    ON_THE_WAY = "On The Way"
    COMPLETED = "Completed"
    CANCELED = "Canceled"

class SalesOrderResponse(BaseModel):
    id: int  # Include the ID in the response
    sales_order_number: str
    reference_number: Optional[str] = None
    date: datetime
    customer_id: int
    description: Optional[str] = None
    sales_order_status: SalesOrderResponseStatus
    sales_order_details: list[SalesOrderDetailCreate]

    class Config:
        orm_mode = True