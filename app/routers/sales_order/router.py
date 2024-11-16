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
    SalesOrderDetailCreate, SalesOrderCreate, SalesOrderUpdate, SalesOrderDeleteResponse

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
def get_sales_orders(
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = Query(None, description="Search by customer name or order ID"),
        order_status: Optional[SalesOrderStatus] = Query(None),
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
        sort_by: Optional[str] = Query("date", description="Sort by 'date', 'status', 'customer', or 'total_amount'"),
        order: Optional[str] = Query("asc", description="Order 'asc' or 'desc'"),
        db: Session = Depends(get_db)
):
    # Build the base query
    sales_order_repository = SalesOrderRepository(db)
    sales_orders = sales_order_repository.list_sales_orders(
        page=page,
        limit=limit,
        search=search,
        order_status=order_status,
        date_from=date_from,
        date_to=date_to,
        customer_id=customer_id,
        sort_by=sort_by,
        order=order
    )
    return [
        SalesOrderResponse(
            id=order.id,
            sales_order_number=order.sales_order_number,
            reference_number=order.reference_number,
            date=order.date,
            customer_id=order.customer_id,
            description=order.description,
            total_amount=order.total_amount,
            sales_order_status=order.sales_order_status,
            sales_order_details=order.sales_order_details
        )
        for order in sales_orders
    ]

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


@sales_order_router.delete("/sales_order/{order_id}", response_model=SalesOrderDeleteResponse)
def delete_sales_order(order_id: int, db: Session = Depends(get_db)):
    # Initialize repository
    sales_order_repository = SalesOrderRepository(db)

    # Optionally, prompt for confirmation here in a UI if needed
    # Proceed to delete the sales order by ID
    result = sales_order_repository.delete_sales_order_by_id(order_id)
    return result

@sales_order_router.put("/{order_id}", response_model=SalesOrderResponse)
def update_sales_order(order_id: int, order_data: SalesOrderUpdate, db: Session = Depends(get_db)):
    repository = SalesOrderRepository(db)
    updated_order = repository.update_sales_order(order_id, order_data)
    if not updated_order:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return updated_order