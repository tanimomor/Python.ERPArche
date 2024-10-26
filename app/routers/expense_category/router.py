import time
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import session
from starlette import status

from app.models.expense_categories.expense_categories import ExpenseCategory
from app.schemas.expense_category.schema import ExpenseCategoryCreate, ExpenseCategoryResponse
from app.database.database import get_db
from app.repositories.expense_category.repository import ExpenseCategoryRepository

expense_category_router = APIRouter(
    prefix='/expense_category',
    tags=['Expense Category']
)

tags_metadata = [
    {"name": "Get"},
    {"name": "Post"},
    {"name": "Put"},
    {"name": "Delete"}
]

@expense_category_router.get('/', response_model=List[ExpenseCategoryResponse], tags=["Get"])
async def get_expense_categories(
        db: session = Depends(get_db),
        category: Optional[str] = Query(None, min_length=1, max_length=100),
        type: Optional[str] = Query(None, min_length=1, max_length=50),
        is_active: Optional[bool] = Query(None)
):
    repository = ExpenseCategoryRepository(db)
    categories = await repository.fetch_all_categories(category=category, type=type, is_active=is_active)
    return [ExpenseCategoryResponse.model_validate(category) for category in categories]


@expense_category_router.get('/{expense_category_id}', response_model=ExpenseCategoryResponse, tags=["Get"])
async def get_expense_category(expense_category_id: int, db: session = Depends(get_db)):
    # Use scalars to extract the first row
    repository = ExpenseCategoryRepository(db)
    expense_category = await  repository.fetch_by_id(expense_category_id)
    if expense_category is None:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return expense_category


@expense_category_router.get('/by-code/{code}', response_model=ExpenseCategoryResponse, tags=["Get"])
async def get_expense_category_by_code(code: str, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    category = await repository.fetch_category_by_code(code)
    if not category:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return ExpenseCategoryResponse.model_validate(category)


@expense_category_router.post('/', response_model=ExpenseCategoryCreate, status_code=status.HTTP_201_CREATED)
async def create_expense_category(expense_category: ExpenseCategoryCreate, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    db_expense_category = await repository.add_expense_category(expense_category)
    if db_expense_category is None:
        raise HTTPException(status_code=400, detail="Code already exists!")
    return db_expense_category


@expense_category_router.put('/{expense_category_id}', response_model=ExpenseCategoryResponse,
                             status_code=status.HTTP_200_OK)
async def update_expense_category(expense_category_id: int, expense_category: ExpenseCategoryCreate,
                                  db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    updated_expense_category = await repository.update_expense_category(expense_category_id, expense_category)

    if updated_expense_category is None:
        raise HTTPException(status_code=404, detail="Expense category not found")

    return updated_expense_category


@expense_category_router.delete("/{id}", response_model=ExpenseCategoryResponse, status_code=status.HTTP_200_OK)
async def delete_expense_category(id: int, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    deleted_expense_category = await repository.delete_expense_category(id)
    if not deleted_expense_category:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return deleted_expense_category
