from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import session
from starlette import status
from app.schemas.expense_category.schema import ExpenseCategoryCreate, ExpenseCategoryResponse
from app.database.database import get_db
from app.repositories.expense_category.repository import ExpenseCategoryRepository

expense_category_router = APIRouter(
    prefix='/expense_category',
    tags=['Expense Category']
)

@expense_category_router.get('/', response_model=List[ExpenseCategoryResponse])
async def get_expense_categories(db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    return repository.get_list()

@expense_category_router.get('/{id}', response_model=ExpenseCategoryResponse)
async def get_expense_category(expense_category_id, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    expense_category = repository.get(expense_category_id)
    if not expense_category:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return expense_category

@expense_category_router.post('/', response_model=ExpenseCategoryCreate, status_code=status.HTTP_201_CREATED)
async def create_expense_category(expense_category: ExpenseCategoryCreate, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    return repository.create(expense_category)

@expense_category_router.put('/{id}', response_model=ExpenseCategoryCreate, status_code=status.HTTP_201_CREATED)
async def create_expense_category(expense_category_id, expense_category: ExpenseCategoryCreate, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    updated_request = repository.update(expense_category_id, expense_category)
    if not updated_request:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return updated_request

@expense_category_router.delete("/{id}", response_model=dict)  # Updated response model for delete
async def delete_leave_request(leave_request_id: int, db: session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    deleted_request = repository.delete(leave_request_id)
    if not deleted_request:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return {"detail": "Leave request deleted successfully"}