from pydantic import BaseModel
from typing import Optional

class CustomerBase(BaseModel):
    name: str
    address: Optional[str]
    phone_number: str
    email: Optional[str]

class Customer(CustomerBase):
    id: int

    class Config:
        orm_mode = True