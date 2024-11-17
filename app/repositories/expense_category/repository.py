from typing import Optional

from fastapi import HTTPException
from sqlalchemy import select, desc, asc, or_, func
from sqlalchemy.orm import Session

from app.models.expense_categories.expense_categories import ExpenseCategory
from app.schemas.expense_category.schema import ExpenseCategoryCreate


class ExpenseCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def fetch_all_categories(
            self,
            search: Optional[str] = None,
            sort_field: str = "id",  # Default sorting by id
            sort_order: str = "desc",  # Default sort order set to "desc"
            limit: int = 10,
            offset: int = 0,
    ):
        # Create the base query
        base_query = select(ExpenseCategory).order_by(desc(ExpenseCategory.id))

        # Apply filters (e.g., search)
        if search:
            base_query = base_query.where(
                or_(
                    ExpenseCategory.category.ilike(f"%{search}%"),
                    ExpenseCategory.code.ilike(f"%{search}%"),
                )
            )

        # Apply sorting (sort by `id` in descending order by default)
        sort_column = getattr(ExpenseCategory, sort_field, None)
        if sort_column:
            if sort_order == "desc":
                base_query = base_query.order_by(desc(sort_column))
            else:
                base_query = base_query.order_by(asc(sort_column))

        # Get the total count of items (before applying limit and offset)
        total_items_query = select(func.count()).select_from(base_query.subquery())
        total_items = self.db.execute(total_items_query).scalar()

        # Apply limit and offset for pagination
        paginated_query = base_query.limit(limit).offset(offset)
        result = self.db.execute(paginated_query)
        items = result.scalars().all()

        return total_items, items

    def fetch_by_id(self, expense_category_id: int):
        return self._get_by_id(expense_category_id)

    def fetch_category_by_code(self, code: str) -> ExpenseCategory:
        result = self.db.execute(select(ExpenseCategory).where(ExpenseCategory.code == code))
        return result.scalars().first()

    def add_expense_category(self, expense_category_request: ExpenseCategoryCreate):
        existing_expense_category = self._get_by_code(expense_category_request.code)
        if existing_expense_category:
            return None
        new_expense_category = ExpenseCategory(**expense_category_request.model_dump())
        self.db.add(new_expense_category)
        self.db.commit()
        self.db.refresh(new_expense_category)
        return new_expense_category

    def update_expense_category(self, expense_category_id: int, expense_category_request: ExpenseCategoryCreate):
        existing_expense_category = self._get_by_id(expense_category_id)
        if not existing_expense_category:
            return None

        if existing_expense_category.code != expense_category_request.code:
            if self._get_by_code(expense_category_request.code):
                raise HTTPException(status_code=400, detail="Code already exists!")

        # Update the existing expense category with the new values
        for key, value in expense_category_request.model_dump().items():
            setattr(existing_expense_category, key, value)

        self.db.commit()
        self.db.refresh(existing_expense_category)
        return existing_expense_category

    def delete_expense_category(self, expense_category_id: int):
        expense_category_to_delete = self._get_by_id(expense_category_id)

        if expense_category_to_delete is None:
            return None

        deleted_expense_category = expense_category_to_delete

        self.db.delete(expense_category_to_delete)
        self.db.commit()
        return deleted_expense_category

    def _get_by_id(self, expense_category_id: int):
        result = self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.id == expense_category_id)
        )
        return result.scalars().first()

    def _get_by_code(self, code: str):
        result = self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.code == code)
        )
        return result.scalars().first()
