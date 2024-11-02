
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class EmployeeID(BaseModel):
    sale_by: Optional[int] = None

class SaleDetail(BaseModel):
    product_id: int = Field(..., description="ID of the product")
    quantity: float = Field(..., description="Quantity of the product sold")
    unit_price: float = Field(..., description="Price per unit of the product")
    item_discount: Optional[float] = Field(default=None, description="Optional discount on the item")

    class Config:
        orm_mode = True  # Allows compatibility with SQLAlchemy models

class CreateSale(BaseModel):
    sale_number: str = Field(..., description="Required sale number")
    reference_number: Optional[str] = Field(default=None, description="Optional reference number")
    description: Optional[str] = Field(default=None, description="Optional description")
    customer_id: Optional[int] = Field(default=None, description="Optional foreign key for customer")
    details: list[SaleDetail] = Field(..., description="List of sale details")

    class Config:
        orm_mode = True  # Allows compatibility with SQLAlchemy models


class SaleDetailResponse(BaseModel):
    id: int = Field(..., description="ID of the sale detail")
    product_id: int = Field(..., description="ID of the product")
    quantity: float = Field(..., description="Quantity of the product sold")
    unit_price: float = Field(..., description="Price per unit of the product")
    item_discount: Optional[float] = Field(default=None, description="Discount on the item")
    sub_total: float = Field(..., description="Subtotal for this sale detail")


class SaleResponse(BaseModel):
    id: int = Field(..., description="ID of the sale")
    sale_number: str = Field(..., description="Sale number")
    reference_number: Optional[str] = Field(default=None, description="Reference number")
    description: Optional[str] = Field(default=None, description="Description of the sale")
    date: datetime = Field(..., description="Date of the sale")
    customer_id: Optional[int] = Field(default=None, description="Customer ID")
    sale_by: Optional[int] = Field(default=None, description="Employee ID who processed the sale")
    details: list[SaleDetailResponse] = Field(..., description="List of sale details")
