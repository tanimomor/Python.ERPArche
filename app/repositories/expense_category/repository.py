from sqlalchemy.orm import Session

from app.models.expense_categories.expense_categories import ExpenseCategory
from app.schemas.expense_category.schema import  ExpenseCategoryCreate


class ExpenseCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_list(self):
        return self.db.query(ExpenseCategory).all()

    def get(self, expense_category_id: int):
        return self.db.query(ExpenseCategory).filter(ExpenseCategory.id == expense_category_id).first()

    def create(self, expense_category_request: ExpenseCategoryCreate):
        db_expense_category = ExpenseCategory(**expense_category_request.model_dump())
        self.db.add(db_expense_category)
        self.db.commit()
        self.db.refresh(db_expense_category)
        return db_expense_category

    def update(self, expense_request_id:int, request: ExpenseCategoryCreate):
        db_expense_category = self.get(expense_request_id)
        if db_expense_category:
            for key, value in request.model_dump().items():
                setattr(db_expense_category, key, value)
            self.db.commit()
            self.db.refresh(db_expense_category)
        return db_expense_category

    def delete(self, expense_category_id: int):
        db_expense_category = self.get(expense_category_id)
        if db_expense_category:
            self.db.delete(db_expense_category)
            self.db.commit()
        return db_expense_category
