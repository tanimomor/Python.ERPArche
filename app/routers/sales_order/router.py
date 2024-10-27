from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from starlette import status

from app.database.database import get_db
from app.models.customers.customers import Customer
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.repositories.sales_order.repository import SalesOrderRepository
from app.schemas.sales_order.schema import SalesOrderResponse, ProductBase, SalesOrderDetailResponse, \
    SalesOrderDetailCreate, SalesOrderCreate, SalesOrderUpdate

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

@sales_order_router.get("/salesorderdetails/", response_model=List[SalesOrderDetailResponse], status_code=200)
async def get_sales_order_details(db: Session = Depends(get_db)):
    sales_order_details = (
        db.query(SalesOrderDetail)
        .join(Product)
        .all()
    )
    return sales_order_details


@sales_order_router.post("/salesorderdetails/", response_model=SalesOrderDetailResponse, status_code=status.HTTP_201_CREATED)
def create_sales_order_detail(
        sales_order_detail: SalesOrderDetailCreate,
        db: Session = Depends(get_db)
):
    # Create a new SalesOrderDetail instance
    new_sales_order_detail = SalesOrderDetail(**sales_order_detail.model_dump())
    new_sales_order_detail.sales_order_id = 1
    new_sales_order_detail.subtotal = 100
    # Add the new record to the session
    db.add(new_sales_order_detail)
    db.commit()
    db.refresh(new_sales_order_detail)  # Refresh to get the latest state with ID

    return new_sales_order_detail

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


@sales_order_router.post("/", response_model=SalesOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_sales_order(order: SalesOrderCreate, db: Session = Depends(get_db)):
    repository = SalesOrderRepository(db)

    sales_order = repository.create_sales_order(order)

    return sales_order


@sales_order_router.put("/{order_id}", response_model=SalesOrderResponse, status_code=status.HTTP_200_OK)
async def update_sales_order(
        order_id: int,
        order: SalesOrderCreate,
        db: Session = Depends(get_db)
):
    repository = SalesOrderRepository(db)

    # Call the update_sales_order method
    updated_sales_order = repository.update_sales_order(order_id, order)
    updated_sales_order = repository.get_sales_order(order_id)
    return updated_sales_order


@sales_order_router.delete("/{sales_order_id}", response_model=SalesOrderResponse, status_code=200)
async def delete_sales_order(sales_order_id: int, db: Session = Depends(get_db)):
    # Find the sales order by ID
    sales_order = db.query(SalesOrder).filter(SalesOrder.id == sales_order_id).first()

    # If sales order doesn't exist, raise a 404 error
    if not sales_order:
        raise HTTPException(status_code=404, detail="Sales order not found")

    # Delete associated SalesOrderDetails first
    for detail in sales_order.sales_order_details:
        db.delete(detail)

    # Now delete the SalesOrder itself
    db.delete(sales_order)
    db.commit()  # Commit the changes to the database

    # Return the deleted sales order details using model_validate
    return SalesOrderResponse.model_validate(sales_order)

