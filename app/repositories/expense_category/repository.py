from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense_categories.expense_categories import ExpenseCategory
from app.schemas.expense_category.schema import  ExpenseCategoryCreate


class ExpenseCategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_categories(self):
        result = await self.db.execute(select(ExpenseCategory))
        return result.scalars().all()

    async def get(self, expense_category_id: int):
        result = await self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.id == expense_category_id)
        )
        expense_category = result.scalars().first()
        return expense_category

    async def create(self, expense_category_request: ExpenseCategoryCreate):
        new_expense_category = ExpenseCategory(**expense_category_request.model_dump())

        existing_category_query = await self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.code == new_expense_category.code)
        )
        if existing_category_query.scalars().first() is not None:
            return None

        self.db.add(new_expense_category)
        await self.db.commit()
        await self.db.refresh(new_expense_category)
        return new_expense_category

    async def update(self, expense_category_id:int, expense_category_request: ExpenseCategoryCreate):
        result = await self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.id == expense_category_id)
        )
        existing_expense_category = result.scalars().first()  # Use scalars to extract the first row

        if not existing_expense_category:
            return None

        if existing_expense_category.code != expense_category_request.code:
            duplicate_category_check = await self.db.execute(
                select(ExpenseCategory).filter(ExpenseCategory.code == expense_category_request.code)
            )
            if duplicate_category_check.scalars().first() is not None:
                raise HTTPException(status_code=400, detail="Code already exists!")

        # Update the existing expense category with the new values
        for key, value in expense_category_request.model_dump().items():
            setattr(existing_expense_category, key, value)

        await self.db.commit()
        await self.db.refresh(existing_expense_category)
        return existing_expense_category

    async def delete(self, expense_category_id: int):
        result = await self.db.execute(
            select(ExpenseCategory).filter(ExpenseCategory.id == expense_category_id)
        )
        expense_category_to_delete = result.scalars().first()

        if expense_category_to_delete is None:
            return None

        deleted_expense_category = expense_category_to_delete

        await self.db.delete(expense_category_to_delete)
        await self.db.commit()
        return deleted_expense_category
