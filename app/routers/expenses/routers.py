from datetime import date
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
import os
import shutil
from app.database.database import get_db
from app.schemas.expenses.schemas import ExpenseCreate, ExpenseOut, MessageResponse
from app.repositories.expenses.repository import ExpenseRepository

router = APIRouter()

# Directory to store uploaded files
UPLOAD_DIRECTORY = "D:/Internship/Wafi Solutions/For pulling backup/create_expensez-data_store/"
os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

SUPPORTED_FILE_TYPES = {
    "application/pdf", "image/jpeg", "image/png", "image/bmp",
    "image/gif", "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}

@router.post("/expenses/", response_model=ExpenseOut)
async def create_expense_endpoint(
    expense_date: date = Form(...),
    amount: float = Form(...),
    proof_of_explanation: str = Form(...),
    notes: Optional[str] = Form(None),
    job_reference: Optional[str] = Form(None),
    category: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    file_path = None
    if file:
        if file.content_type not in SUPPORTED_FILE_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    expense_data = ExpenseCreate(
        expense_date=expense_date,
        amount=amount,
        proof_of_explanation=proof_of_explanation,
        notes=notes,
        job_reference=job_reference,
        category=category
    )

    expense_repo = ExpenseRepository(db)
    db_expense = expense_repo.create_expense(expense=expense_data, file_path=file_path)
    return db_expense

@router.get("/expenses/", response_model=List[ExpenseOut])
def read_expenses(expense_id: Optional[int] = None, skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    expense_repo = ExpenseRepository(db)
    expenses = expense_repo.get_expenses(expense_id=expense_id, skip=skip, limit=limit)
    if expense_id is not None and not expenses:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    return expenses

@router.delete("/expenses/{expense_id}", response_model=MessageResponse)
def delete_expense_endpoint(expense_id: int, db: Session = Depends(get_db)) -> Dict[str, str]:
    expense_repo = ExpenseRepository(db)
    result = expense_repo.delete_expense(expense_id=expense_id)
    return result

@router.put("/expenses/{expense_id}", response_model=ExpenseOut)
def update_expense_endpoint(
    expense_id: int,
    expense_date: date = Form(...),
    amount: float = Form(...),
    proof_of_explanation: str = Form(...),
    notes: Optional[str] = Form(None),
    job_reference: Optional[str] = Form(None),
    category: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    file_path = None
    if file:
        if file.content_type not in SUPPORTED_FILE_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    expense_data = ExpenseCreate(
        expense_date=expense_date,
        amount=amount,
        proof_of_explanation=proof_of_explanation,
        notes=notes,
        job_reference=job_reference,
        category=category
    )

    expense_repo = ExpenseRepository(db)
    updated_expense = expense_repo.update_expense(expense_id=expense_id, expense_data=expense_data, file_path=file_path)
    return updated_expense
