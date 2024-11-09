from datetime import date
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.expenses.expenses import Expense
from app.schemas.expenses.schemas import ExpenseCreate
from decimal import Decimal


class ExpenseRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_expense(self, expense: ExpenseCreate, file_path: str) -> Expense:
        if expense.expense_date > date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Expense date cannot be in the future."
            )

        db_expense = Expense(
            expense_date=expense.expense_date,
            amount=Decimal(expense.amount),
            file_path=file_path,
            proof_of_explanation=expense.proof_of_explanation,
            notes=expense.notes,
            job_reference=expense.job_reference,
            category=expense.category,
        )
        self.db.add(db_expense)
        self.db.commit()
        self.db.refresh(db_expense)
        return db_expense

    def get_expenses(self, expense_id: Optional[int] = None, skip: int = 0, limit: int = 10) -> List[Expense]:
        query = self.db.query(Expense.id, Expense.expense_date, Expense.category, Expense.amount)
        if expense_id:
            query = query.filter(Expense.id == expense_id)
        return query.offset(skip).limit(limit).all()

    def delete_expense(self, expense_id: int) -> dict:
        expense = self.db.query(Expense).filter(Expense.id == expense_id).first()
        if not expense:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found"
            )
        self.db.delete(expense)
        self.db.commit()
        return {"message": "Expense deleted successfully"}

    def update_expense(self, expense_id: int, expense_data: ExpenseCreate, file_path: Optional[str]) -> Expense:
        expense = self.db.query(Expense).filter(Expense.id == expense_id).first()
        if not expense:
            raise HTTPException(status_code=404, detail="Expense not found")

        # Update expense fields
        expense.expense_date = expense_data.expense_date
        expense.amount = Decimal(expense_data.amount)
        expense.proof_of_explanation = expense_data.proof_of_explanation
        expense.notes = expense_data.notes
        expense.job_reference = expense_data.job_reference
        expense.category = expense_data.category

        if file_path:
            expense.file_path = file_path

        self.db.commit()
        self.db.refresh(expense)
        return expense
