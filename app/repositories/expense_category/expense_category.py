from sqlalchemy.orm import Session

from app.models.expense_category.expense_category import ExpenseCategoryModel
from app.schemas.expense_category.expense_category import ExpenseCategoryBase


class ExpenseCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_list(self, skip: int = 0, limit: int = 10):
        return self.db.query(ExpenseCategoryModel).offset(skip).limit(limit).all()

    def get(self, category_id: int):
        return self.db.query(ExpenseCategoryModel).filter(ExpenseCategoryModel.id == category_id).first()

    def create(self, expense_category: ExpenseCategoryBase):
        db_expense_category = ExpenseCategoryModel(**expense_category.dict())
        self.db.add(db_expense_category)
        self.db.commit()
        self.db.refresh(db_expense_category)
        return db_expense_category

    def update(self, category_id: int, expense_category: ExpenseCategoryBase):
        db_expense_category = self.get(category_id)
        if not db_expense_category:
            return None
        for key, value in expense_category.dict().items():
            setattr(db_expense_category, key, value)
        self.db.commit()
        self.db.refresh(db_expense_category)
        return db_expense_category

    def delete(self, category_id: int):
        db_expense_category = self.get(category_id)
        if db_expense_category:
            self.db.delete(db_expense_category)
            self.db.commit()
