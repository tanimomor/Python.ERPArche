# routers.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...database.database import get_db  # Adjust this based on your actual import path
from ...repositories.update_sales_order.repository import SalesOrderRepository
from ...schemas.update_sales_order.schema import SalesOrderUpdate, SalesOrderResponse
router = APIRouter(tags=["Update Sales Order"])

@router.get("/sales-orders/{order_id}", response_model=SalesOrderResponse)
def get_sales_order(order_id: int, db: Session = Depends(get_db)):
    repository = SalesOrderRepository(db)
    sales_order = repository.get_sales_order(order_id)
    if not sales_order:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return sales_order

@router.put("/sales-orders/{order_id}", response_model=SalesOrderResponse)
def update_sales_order(order_id: int, order_data: SalesOrderUpdate, db: Session = Depends(get_db)):
    repository = SalesOrderRepository(db)
    updated_order = repository.update_sales_order(order_id, order_data)
    if not updated_order:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return updated_order