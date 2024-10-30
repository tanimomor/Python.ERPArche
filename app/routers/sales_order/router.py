from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload
from starlette import status
from app.database.database import get_db
from app.models.customers.customers import Customer
from app.models.products.products import Product
from app.models.sales_orders.sales_orders import SalesOrder, SalesOrderDetail, SalesOrderStatus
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


@sales_order_router.get("/", response_model=List[SalesOrderResponse])
def list_sales_orders(
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = Query(None, description="Search by customer name or order ID"),
        order_status: Optional[SalesOrderStatus] = Query(None),
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        sort_by: Optional[str] = Query("date", description="Sort by 'date', 'status', 'customer', or 'total_amount'"),
        order: Optional[str] = Query("asc", description="Order 'asc' or 'desc'"),
        db: Session = Depends(get_db)
):
    # Build the base query
    query = db.query(SalesOrder)

    # Join customer for search by customer name
    if search:
        query = query.join(Customer).filter(
            (Customer.name.ilike(f"%{search}%")) |
            (SalesOrder.sales_order_number.ilike(f"%{search}%"))
        )

    # Apply filters
    if order_status:
        query = query.filter(SalesOrder.sales_order_status == order_status)
    if date_from and date_to:
        query = query.filter(SalesOrder.date.between(date_from, date_to))
    elif date_from:
        query = query.filter(SalesOrder.date >= date_from)
    elif date_to:
        query = query.filter(SalesOrder.date <= date_to)

    # Sorting
    if sort_by == "date":
        query = query.order_by(SalesOrder.date.desc() if order == "desc" else SalesOrder.date.asc())
    elif sort_by == "status":
        query = query.order_by(
            SalesOrder.sales_order_status.desc() if order == "desc" else SalesOrder.sales_order_status.asc())
    elif sort_by == "customer":
        query = query.join(Customer).order_by(Customer.name.desc() if order == "desc" else Customer.name.asc())
    elif sort_by == "total_amount":
        # Assuming there's a calculated column for total_amount
        query = query.order_by(SalesOrder.total_amount.desc() if order == "desc" else SalesOrder.total_amount.asc())

    # Pagination
    total_orders = query.count()
    sales_orders = query.offset((page - 1) * limit).limit(limit).all()

    # Convert to response model
    sales_order_responses = [
        SalesOrderResponse(
            id=order.id,
            sales_order_number=order.sales_order_number,
            reference_number=order.reference_number,
            date=order.date,
            customer_id=order.customer_id,
            description=order.description,
            sales_order_status=order.sales_order_status,
            sales_order_details=order.sales_order_details
        )
        for order in sales_orders
    ]

    return sales_order_responses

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
