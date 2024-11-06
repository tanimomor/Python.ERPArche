# app/routers/sales_return/routers.py
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.sales_return.repository import SalesReturnRepository
from app.schemas.sales_return.schemas import SalesReturnCreateSchema, SalesReturnResponseSchema, SalesReturnUpdateSchema
from app.database.database import get_db

router = APIRouter()


def get_sales_return_repository(db: Session = Depends(get_db)):
    return SalesReturnRepository(db)


@router.post("/sales_return", response_model=SalesReturnResponseSchema)
def create_sales_return_endpoint(sales_return: SalesReturnCreateSchema, repository: SalesReturnRepository = Depends(get_sales_return_repository)):
    created_sales_return = repository.create_sales_return(sales_return)
    if not created_sales_return:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sales return could not be created.")
    return created_sales_return


@router.get("/sales_return", response_model=List[SalesReturnResponseSchema])
@router.get("/sales_return/{sales_return_id}", response_model=SalesReturnResponseSchema)
def get_sales_return_endpoint(sales_return_id: Optional[int] = None, repository: SalesReturnRepository = Depends(get_sales_return_repository)):
    if sales_return_id:
        sales_return = repository.get_sales_return(sales_return_id)
        if not sales_return:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales return not found.")
        return sales_return
    else:
        return repository.get_all_sales_returns()


@router.delete("/sales_return/{sales_return_id}")
def delete_sales_return_endpoint(sales_return_id: int, repository: SalesReturnRepository = Depends(get_sales_return_repository)):
    confirmation = repository.delete_sales_return(sales_return_id)
    return confirmation


@router.put("/sales_return/{sales_return_id}", response_model=SalesReturnResponseSchema)
def update_sales_return_endpoint(sales_return_id: int, update_data: SalesReturnUpdateSchema, repository: SalesReturnRepository = Depends(get_sales_return_repository)):
    updated_sales_return = repository.update_sales_return(sales_return_id, update_data)
    return updated_sales_return
