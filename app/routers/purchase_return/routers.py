from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional

from app.database.database import get_db
from app.models.employees.employees import Employee
from app.models.purchase.purchase import Purchase, PurchaseDetail
from app.models.purchase_return.purchase_return import PurchaseReturn, PurchaseReturnDetail
from app.models.suppliers.suppliers import Supplier
from app.schemas.employees.schemas import EmployeeResponse
from app.schemas.purchase.schema import PurchaseResponse, PurchaseDetailResponse
from app.schemas.purchase_return.schemas import PurchaseReturnResponse, PurchaseReturnDetailResponse, \
    PurchaseReturnCreate, PurchaseReturnStatus
from app.schemas.suppliers.schemas import SupplierResponse

purchase_return_router = APIRouter(
    prefix='/purchase-returns',
    tags=['Purchase Returns']
)

purchase_return_router_utilities = APIRouter(
    prefix='/purchase-returns-utilities',
    tags=['Purchase Returns Utilities'],)


@purchase_return_router.post("/", response_model=PurchaseReturnResponse)
def create_purchase_return(
    purchase_return_data: PurchaseReturnCreate,
    db: Session = Depends(get_db)
):
    original_purchase = db.query(Purchase).filter(Purchase.id == purchase_return_data.original_purchase_id).first()
    if not original_purchase:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original purchase not found")

    original_product_ids = {detail.product_id for detail in original_purchase.purchase_details}

    # Step 1: Create the main PurchaseReturn entry
    new_purchase_return = PurchaseReturn(
        return_number=purchase_return_data.return_number,
        reference_number=purchase_return_data.reference_number,
        return_date=purchase_return_data.return_date,
        reason=purchase_return_data.reason,
        supplier_id=purchase_return_data.supplier_id,
        processed_by=purchase_return_data.processed_by,
        original_purchase_id=purchase_return_data.original_purchase_id,
        status=PurchaseReturnStatus.pending,
        total_amount=Decimal(0)  # Start with zero, will update after calculation
    )

    db.add(new_purchase_return)
    db.flush()  # Assigns an ID to new_purchase_return without committing

    # Step 2: Calculate total amount and add PurchaseReturnDetail entries
    total_amount = Decimal(0)
    for detail_data in purchase_return_data.purchase_return_details:
        if detail_data.product_id not in original_product_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product ID {detail_data.product_id} is not part of the original purchase"
            )
        
        quantity_returned = Decimal(detail_data.quantity_returned)
        unit_price = Decimal(detail_data.unit_price)
        item_discount = Decimal(detail_data.item_discount or 0)

        sub_total = quantity_returned * unit_price - item_discount
        total_amount += sub_total

        # Create each PurchaseReturnDetail record
        new_detail = PurchaseReturnDetail(
            purchase_return_id=new_purchase_return.id,
            product_id=detail_data.product_id,
            quantity_returned=quantity_returned,
            unit_price=unit_price,
            sub_total=sub_total,
            item_discount=item_discount
        )
        db.add(new_detail)

    # Step 3: Update the total_amount of PurchaseReturn and commit
    new_purchase_return.total_amount = total_amount
    db.commit()

    # Refresh the object to load all related data
    db.refresh(new_purchase_return)
    return new_purchase_return


@purchase_return_router.get("/", response_model=List[PurchaseReturnResponse], status_code=status.HTTP_200_OK)
def get_purchase_returns(
        status: Optional[str] = Query(None, description="Filter by return status, e.g., 'Pending' or 'Completed'"),
        start_date: Optional[datetime] = Query(None, description="Filter returns from this date"),
        end_date: Optional[datetime] = Query(None, description="Filter returns up to this date"),
        page: int = Query(1, description="Page number"),
        page_size: int = Query(10, description="Items per page"),
        db: Session = Depends(get_db)
):
    # Base query
    query = db.query(PurchaseReturn)

    # Apply status filter if provided
    if status:
        query = query.filter(PurchaseReturn.status == status)

    # Apply date range filter if provided
    if start_date and end_date:
        query = query.filter(and_(PurchaseReturn.return_date >= start_date, PurchaseReturn.return_date <= end_date))
    elif start_date:
        query = query.filter(PurchaseReturn.return_date >= start_date)
    elif end_date:
        query = query.filter(PurchaseReturn.return_date <= end_date)

    # Sort by date in descending order
    query = query.order_by(PurchaseReturn.return_date.desc())

    # Apply pagination
    offset = (page - 1) * page_size
    purchase_returns = query.offset(offset).limit(page_size).all()

    return purchase_returns







"""
    Utilities
"""
@purchase_return_router_utilities.get("/suppliers", response_model=List[SupplierResponse], status_code=status.HTTP_200_OK)
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Supplier).all()
    return employees

@purchase_return_router_utilities.get("/employees", response_model=List[EmployeeResponse], status_code=status.HTTP_200_OK)
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return employees

@purchase_return_router_utilities.get("/purchases", response_model=List[PurchaseResponse], status_code=status.HTTP_200_OK)
def get_purchases(db: Session = Depends(get_db)):
    purchases = db.query(Purchase).all()
    return purchases

@purchase_return_router_utilities.get("/purchase-details", response_model=List[PurchaseDetailResponse], status_code=status.HTTP_200_OK)
def get_purchase_details(db: Session = Depends(get_db)):
    purchase_details = db.query(PurchaseDetail).all()
    return purchase_details


@purchase_return_router_utilities.get("/purchase-return-details", response_model=List[PurchaseReturnDetailResponse], status_code=status.HTTP_200_OK)
def get_purchase_return_details(db: Session = Depends(get_db)):
    purchase_return_details = db.query(PurchaseReturnDetail).all()
    return purchase_return_details