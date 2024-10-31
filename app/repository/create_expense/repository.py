# from http.client import HTTPException
from datetime import date
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.create_expense.models import Expense
from app.schemas.create_expense.schemas import ExpenseCreate



def create_expense(db: Session, expense: ExpenseCreate, file_path: str):
    # Validate that the date is not in the future
    if expense.expense_date > date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expense date cannot be in the future."
        )

    db_expense = Expense(
        expense_date=expense.expense_date,
        amount=expense.amount,
        file_path=file_path,
        proof_of_explanation=expense.proof_of_explanation,
        notes=expense.notes,
        job_reference=expense.job_reference,
        category=expense.category,
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

# def get_expenses(db: Session, skip: int = 0, limit: int = 10):
#     return db.query(Expense).offset(skip).limit(limit).all()

# def get_expenses(db: Session, skip: int = 0, limit: int = 10):
#     return db.query(Expense).offset(skip).limit(limit).all()

def get_expenses(db: Session, expense_id: Optional[int] = None, skip: int = 0, limit: int = 10):
    print(Expense.id)
    query = db.query(Expense.id, Expense.expense_date, Expense.category, Expense.amount)
    if expense_id is not None:
        query = query.filter(Expense.id == expense_id)
    return query.offset(skip).limit(limit).all()


# delete data
def delete_expense(db: Session, expense_id: int):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted successfully"}

# # Delete data
# def delete_expense(db: Session, expense_id: int):
#     expense = db.query(Expense).filter(Expense.id == expense_id).first()
#     if expense is None:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Expense not found"
#         )
#     db.delete(expense)
#     db.commit()
#     return {"message": "Expense deleted successfully"}

#update data
def update_expense(db: Session, expense_id: int, expense_data: ExpenseCreate, file_path: Optional[str]):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    # Update expense fields
    expense.expense_date = expense_data.expense_date
    expense.amount = expense_data.amount
    expense.proof_of_explanation = expense_data.proof_of_explanation
    expense.notes = expense_data.notes
    expense.job_reference = expense_data.job_reference
    expense.category = expense_data.category

    # Update file path only if a new file is uploaded
    if file_path:
        expense.file_path = file_path

    db.commit()
    db.refresh(expense)
    return expense