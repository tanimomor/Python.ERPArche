from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.database import get_db
from app.models.employees.employees import Employee
from app.models.purchase.purchase import Purchase, PurchaseDetail
from app.models.purchase_return.purchase_return import PurchaseReturn, PurchaseReturnDetail
from app.models.suppliers.suppliers import Supplier
from app.schemas.employees.schemas import EmployeeResponse
from app.schemas.purchase.schema import PurchaseResponse, PurchaseDetailResponse
from app.schemas.purchase_return.schemas import PurchaseReturnResponse, PurchaseReturnDetailResponse
from app.schemas.suppliers.schemas import SupplierResponse

purchase_return_router = APIRouter()

@purchase_return_router.get("/suppliers", response_model=List[SupplierResponse], status_code=status.HTTP_200_OK)
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Supplier).all()
    return employees

@purchase_return_router.get("/employees", response_model=List[EmployeeResponse], status_code=status.HTTP_200_OK)
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return employees

@purchase_return_router.get("/purchases", response_model=List[PurchaseResponse], status_code=status.HTTP_200_OK)
def get_purchases(db: Session = Depends(get_db)):
    purchases = db.query(Purchase).all()
    return purchases

@purchase_return_router.get("/purchase-details", response_model=List[PurchaseDetailResponse], status_code=status.HTTP_200_OK)
def get_purchase_details(db: Session = Depends(get_db)):
    purchase_details = db.query(PurchaseDetail).all()
    return purchase_details

@purchase_return_router.get("/purchase-returns", response_model=List[PurchaseReturnResponse], status_code=status.HTTP_200_OK)
def get_purchase_returns(db: Session = Depends(get_db)):
    purchase_returns = db.query(PurchaseReturn).all()
    return purchase_returns

@purchase_return_router.get("/purchase-return-details", response_model=List[PurchaseReturnDetailResponse], status_code=status.HTTP_200_OK)
def get_purchase_return_details(db: Session = Depends(get_db)):
    purchase_return_details = db.query(PurchaseReturnDetail).all()
    return purchase_return_details