# app/schemas/sales_return/schemas.py
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class SalesReturnDetailSchema(BaseModel):
    product_id: int
    quantity_returned: float
    unit_price: float
    sub_total: float
    item_discount: Optional[float] = 0.0

    class Config:
        orm_mode = True

class SalesReturnCreateSchema(BaseModel):
    return_number: str
    reference_number: Optional[str] = None
    return_date: datetime
    reason: Optional[str] = None
    customer_id: int
    processed_by: Optional[int] = None
    original_sale_id: int
    sales_return_details: List[SalesReturnDetailSchema]

class SalesReturnResponseSchema(BaseModel):
    id: int
    return_number: str
    reference_number: Optional[str] = None
    return_date: datetime
    reason: Optional[str]
    customer_id: int
    processed_by: Optional[int]
    original_sale_id: int
    status: str
    sales_return_details: List[SalesReturnDetailSchema]

    class Config:
        orm_mode = True




# app/schemas/sales_return/schemas.py
# from datetime import datetime
# from typing import List, Optional
# from pydantic import BaseModel
#
#
# class SalesReturnDetailSchema(BaseModel):
#     product_id: int
#     quantity_returned: float
#     unit_price: float
#     sub_total: float
#     item_discount: Optional[float] = 0.0
#
#     class Config:
#         orm_mode = True
#
#
# class SalesReturnCreateSchema(BaseModel):
#     return_number: str
#     reference_number: Optional[str] = None
#     return_date: datetime
#     reason: Optional[str] = None
#     customer_id: int
#     processed_by: Optional[int] = None
#     original_sale_id: int
#     sales_return_details: List[SalesReturnDetailSchema]
#
#
# class SalesReturnResponseSchema(BaseModel):
#     id: int
#     return_number: str
#     reference_number: Optional[str] = None
#     return_date: datetime
#     reason: Optional[str]
#     customer_id: int
#     processed_by: Optional[int]
#     original_sale_id: int
#     status: str
#     sales_return_details: List[SalesReturnDetailSchema]
#
#     class Config:
#         orm_mode = True