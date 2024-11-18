# app/routers/customer_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.customers.schema import Customer
from app.repositories.customers.repository import CustomerRepository

router = APIRouter()

@router.get("/customers/{customer_id}", response_model=Customer)
def get_customer_route(customer_id: int, db: Session = Depends(get_db)):
    customer_repo = CustomerRepository(db)
    customer = customer_repo.get_customer_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.get("/customers/", response_model=list[Customer])
def get_customers_route(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    customer_repo = CustomerRepository(db)
    return customer_repo.get_customers(skip=skip, limit=limit)
