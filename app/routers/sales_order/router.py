from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from starlette import status
from app.database.database import get_db
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail
from app.repositories.sales_order.repository import SalesOrderRepository
from app.schemas.sales_order.schema import SalesOrderResponse, ProductBase, SalesOrderDetailResponse, \
    SalesOrderDetailCreate, SalesOrderCreate, SalesOrderUpdate

sales_order_utilities = APIRouter(
    prefix='/utilites',
    tags=['Sales Order Utilities'],)
sales_order_router = APIRouter(
    prefix='/sales_orders',
    tags=['Sales Orders']
)

@sales_order_utilities.get("/products/", response_model=List[ProductBase], status_code=200)
async def get_app_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@sales_order_utilities.get("/salesorderdetails/", response_model=List[SalesOrderDetailResponse], status_code=200)
async def get_sales_order_details(db: Session = Depends(get_db)):
    sales_order_details = (
        db.query(SalesOrderDetail)
        .join(Product)
        .all()
    )
    return sales_order_details

@sales_order_utilities.get("/salesorderdetails/", response_model=List[SalesOrderDetailResponse], status_code=200)
async def get_sales_order_details(db: Session = Depends(get_db)):
    sales_order_details = (
        db.query(SalesOrderDetail)
        .join(Product)
        .all()
    )
    return sales_order_details


@sales_order_utilities.post("/salesorderdetails/", response_model=SalesOrderDetailResponse, status_code=status.HTTP_201_CREATED)
def create_sales_order_detail(
        sales_order_detail: SalesOrderDetailCreate,
        db: Session = Depends(get_db)
):
    new_sales_order_detail = SalesOrderDetail(**sales_order_detail.model_dump())
    new_sales_order_detail.sales_order_id = 1
    new_sales_order_detail.subtotal = 100
    db.add(new_sales_order_detail)
    db.commit()
    db.refresh(new_sales_order_detail)
    return new_sales_order_detail

@sales_order_router.get("/", response_model=List[SalesOrderResponse], status_code=200)
async def get_all_sales_orders(db: Session = Depends(get_db)):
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
