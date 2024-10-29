import time
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session  # Change this to Session for synchronous use
from starlette import status

from app.database.database import get_db
from app.schemas.expense_category.schema import ExpenseCategoryCreate, ExpenseCategoryResponse
from app.repositories.expense_category.repository import ExpenseCategoryRepository

expense_category_router = APIRouter(
    prefix='/expense_category',
    tags=['Expense Category']
)

@expense_category_router.get('/', response_model=List[ExpenseCategoryResponse])
def get_expense_categories(
        db: Session = Depends(get_db),  # Changed to Session
        category: Optional[str] = Query(None, min_length=1, max_length=100),
        type: Optional[str] = Query(None, min_length=1, max_length=50),
        is_active: Optional[bool] = Query(None)
):
    repository = ExpenseCategoryRepository(db)
    categories = repository.fetch_all_categories(category=category, type=type, is_active=is_active)  # Removed await
    return [ExpenseCategoryResponse.model_validate(category) for category in categories]


@expense_category_router.get('/{expense_category_id}', response_model=ExpenseCategoryResponse)
def get_expense_category(expense_category_id: int, db: Session = Depends(get_db)):  # Changed to Session
    repository = ExpenseCategoryRepository(db)
    expense_category = repository.fetch_by_id(expense_category_id)  # Removed await
    if expense_category is None:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return expense_category


@expense_category_router.get('/by-code/{code}', response_model=ExpenseCategoryResponse)
def get_expense_category_by_code(code: str, db: Session = Depends(get_db)):  # Changed to Session
    repository = ExpenseCategoryRepository(db)
    category = repository.fetch_category_by_code(code)  # Removed await
    if not category:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return ExpenseCategoryResponse.model_validate(category)


@expense_category_router.post('/', response_model=ExpenseCategoryResponse, status_code=status.HTTP_201_CREATED)
def create_expense_category(expense_category: ExpenseCategoryCreate, db: Session = Depends(get_db)):  # Changed to Session
    repository = ExpenseCategoryRepository(db)
    db_expense_category = repository.add_expense_category(expense_category)  # Removed await
    if db_expense_category is None:
        raise HTTPException(status_code=400, detail="Code already exists!")
    return db_expense_category


@expense_category_router.put('/{expense_category_id}', response_model=ExpenseCategoryResponse,
                             status_code=status.HTTP_200_OK)
def update_expense_category(expense_category_id: int, expense_category: ExpenseCategoryCreate,
                            db: Session = Depends(get_db)):  # Changed to Session
    repository = ExpenseCategoryRepository(db)
    updated_expense_category = repository.update_expense_category(expense_category_id, expense_category)  # Removed await

    if updated_expense_category is None:
        raise HTTPException(status_code=404, detail="Expense category not found")

    return updated_expense_category


@expense_category_router.delete("/{id}", response_model=ExpenseCategoryResponse, status_code=status.HTTP_200_OK)
def delete_expense_category(id: int, db: Session = Depends(get_db)):  # Changed to Session
    repository = ExpenseCategoryRepository(db)
    deleted_expense_category = repository.delete_expense_category(id)  # Removed await
    if not deleted_expense_category:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return deleted_expense_category
