# app/routers/create_sales_return/routers.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.repository.create_sales_return.repository import create_sales_return, get_sales_return
from app.repository.update_sales_return.repository import update_sales_return
from app.schemas.create_sales_return.schemas import SalesReturnCreateSchema, SalesReturnResponseSchema
from app.database.database import get_db
from app.schemas.update_sales_return.schemas import SalesReturnUpdateSchema

router = APIRouter()

@router.post("/sales_return", response_model=SalesReturnResponseSchema)
def create_sales_return_endpoint(sales_return: SalesReturnCreateSchema, db: Session = Depends(get_db)):
    created_sales_return = create_sales_return(db, sales_return)
    if not created_sales_return:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sales return could not be created.")
    return created_sales_return

@router.get("/sales_return/{sales_return_id}", response_model=SalesReturnResponseSchema)
def get_sales_return_endpoint(sales_return_id: int, db: Session = Depends(get_db)):
    sales_return = get_sales_return(db, sales_return_id)
    if not sales_return:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")
    return sales_return

@router.put("/sales_return/{sales_return_id}", response_model=SalesReturnResponseSchema)
def update_sales_return_endpoint(sales_return_id: int, update_data: SalesReturnUpdateSchema, db: Session = Depends(get_db)):
    updated_sales_return = update_sales_return(db, sales_return_id, update_data)
    return updated_sales_return