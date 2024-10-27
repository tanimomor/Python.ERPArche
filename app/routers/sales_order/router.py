from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from app.database.database import get_db
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.repositories.sales_order.repository import SalesOrderRepository
from app.schemas.sales_order.schema import  SalesOrderResponse, ProductBase, SalesOrderDetailResponse

sales_order_router = APIRouter()


@sales_order_router.get("/products/", response_model=List[ProductBase], status_code=200)
async def get_app_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@sales_order_router.get("/salesorderdetails/", response_model=List[SalesOrderDetailResponse], status_code=200)
async def get_sales_order_details(db: Session = Depends(get_db)):
    sales_order_details = (
        db.query(SalesOrderDetail)
        .join(Product)
        .all()
    )
    return sales_order_details

@sales_order_router.get("/", response_model=List[SalesOrderResponse], status_code=200)
async def get_all_sales_orders(db: Session = Depends(get_db)):
    # Use eager loading to include details with each sales order
    sales_orders = db.query(SalesOrder).options(selectinload(SalesOrder.sales_order_details)).all()
    return sales_orders

@sales_order_router.get("/{order_id}", response_model=SalesOrderResponse, status_code=200)
async def get_sales_order_by_id(order_id: int, db: Session = Depends(get_db)):
    repository = SalesOrderRepository(db)
    order = repository.get_sales_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

# @sales_order_router.post("/", response_model=SalesOrderCreate, status_code=201)
# async def create_sales_order(order: SalesOrderCreate, db: Session = Depends(get_db)):
#     repository = SalesOrderRepository(db)
#     created_order = repository.create_sales_order(order)
#     return created_order
#
# @sales_order_router.put("/{order_id}", status_code=200)
# async def update_sales_order(order_id: int, order: SalesOrderUpdate, db: Session = Depends(get_db)):
#     repository = SalesOrderRepository(db)
#     updated_order = repository.update_sales_order(order_id, order)
#     if not updated_order:
#         raise HTTPException(status_code=404, detail="Order not found or cannot be updated")
#     return updated_order
