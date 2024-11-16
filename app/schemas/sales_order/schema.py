from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional

from app.models.sales_orders.sales_orders import SalesOrderStatus

class ProductBase(BaseModel):
    id: int = Field(..., description="Unique identifier for the product")
    name: str = Field(..., description="The name of the product")
    code: str = Field(..., description="The unique product code")
    purchase_price: Decimal = Field(..., description="The purchase price of the product")
    sale_price: Decimal = Field(..., description="The sale price of the product")

    # model_config = ConfigDict(from_attributes=True)
    class Config:
        from_attributes = True

########### START: Sale Order Detail Schema ###########

class SalesOrderDetailBase(BaseModel):
    product_id: int = Field(..., description="ID of the associated product")
    quantity: float = Field(..., gt=0, description="Quantity of the product, must be greater than zero")
    unit_price: float = Field(..., gt=0, description="Price per unit of the product, must be greater than zero")
    item_discount: Optional[float] = Field(0, ge=0, description="Optional discount for the item, must be zero or greater")

    model_config = ConfigDict(from_attributes=True)

class SalesOrderDetailCreate(SalesOrderDetailBase):
    pass

class SalesOrderDetailResponse(SalesOrderDetailBase):
    sales_order_id: int = Field(..., description="ID of the associated sales order")
    id: int = Field(..., description="Unique identifier for the sales order detail")
    subtotal: float = Field(..., gt=0, description="Total price of the order line, must be greater than zero")
    product: ProductBase

    class Config:
        from_attributes = True

########### ENDS: Sale Order Detail Schema ###########

class SalesOrderCreate(BaseModel):
    sales_order_number: str
    reference_number: str = None
    customer_id: int
    description: str = None
    details: List[SalesOrderDetailCreate]

    model_config = ConfigDict(from_attributes=True)

class SalesOrderUpdate(BaseModel):
    sales_order_status: SalesOrderStatus
    description: str = None

class SalesOrderResponse(BaseModel):
    id: int
    sales_order_number: str
    reference_number: Optional[str]
    date: datetime
    customer_id: int
    description: Optional[str]
    total_amount: Optional[float] = None
    sales_order_status: SalesOrderStatus
    sales_order_details: List[SalesOrderDetailResponse]

    model_config = ConfigDict(from_attributes=True)


class SalesOrderDeleteResponse(BaseModel):
    message: str = Field(..., description="Confirmation message for successful deletion")
    id: int = Field(..., description="ID of the deleted sales order")

    class Config:
        from_attributes = True


#Schema to Update a Sales Order
class UpdateSalesOrderStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    ON_THE_WAY = "ON_THE_WAY"
    COMPLETED = "COMPLETED"
    CANCELED = "CANCELED"
    

class UpdateSalesOrderBase(BaseModel):
    sales_order_number: str
    reference_number: Optional[str] = None
    date: datetime
    customer_id: int
    description: Optional[str] = None
    sales_order_status: UpdateSalesOrderStatus
    sales_order_details: list[SalesOrderDetailCreate]

class SalesOrderUpdate(UpdateSalesOrderBase):

    class Config:
        orm_mode = True