from pydantic import BaseModel
from datetime import date
from typing import Optional

class ExpenseBase(BaseModel):
    expense_date: date
    amount: float
    proof_of_explanation: str
    notes: Optional[str] = None
    job_reference: Optional[str] = None
    category: str

class ExpenseCreate(ExpenseBase):
    pass

# class ExpenseOut(ExpenseBase):
#     id: int
#     file_path: Optional[str] = None  # Path to the uploaded file
#
#     class Config:
#         orm_mode = True


class ExpenseOut(BaseModel):
    id: int
    expense_date: date
    category: str
    amount: float

    class Config:
        orm_mode = True

class MessageResponse(BaseModel):
    message: str

