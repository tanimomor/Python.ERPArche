from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List


router = APIRouter(prefix="/expense-category", tags=["ExpenseCategory"])


@router.get("/", response_model=List[ExpenseCategory])
def get_expense_categories(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    return repository.get_list(skip=skip, limit=limit)


@router.get("/{category_id}", response_model=ExpenseCategory)
def get_expense_category(category_id: int, db: Session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    category = repository.get(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Expense category not found")
    return category


@router.post("/", response_model=ExpenseCategory)
def create_expense_category(expense_category: ExpenseCategoryBase, db: Session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    return repository.create(expense_category)


@router.put("/{category_id}", response_model=ExpenseCategory)
def update_expense_category(category_id: int, expense_category: ExpenseCategoryBase, db: Session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    return repository.update(category_id, expense_category)


@router.delete("/{category_id}", response_model=dict)
def delete_expense_category(category_id: int, db: Session = Depends(get_db)):
    repository = ExpenseCategoryRepository(db)
    repository.delete(category_id)
    return {"message": "Expense category deleted successfully"}
