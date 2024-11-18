# app/schemas/product_schema.py
from pydantic import BaseModel
from decimal import Decimal
from typing import Optional

class ProductBase(BaseModel):
    name: str
    code: str
    purchase_price: Optional[Decimal]
    sale_price: Optional[Decimal]

class Product(ProductBase):
    id: int

    class Config:
        orm_mode = True
