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
from app.repositories.purchase_return.repository import PurchaseReturnRepository
from app.schemas.employees.schemas import EmployeeResponse
from app.schemas.purchase.schema import PurchaseResponse, PurchaseDetailResponse
from app.schemas.purchase_return.schemas import PurchaseReturnResponse, PurchaseReturnDetailResponse, \
    PurchaseReturnCreate
from app.schemas.suppliers.schemas import SupplierResponse

purchase_return_router = APIRouter(
    prefix='/purchase-returns',
    tags=['Purchase Returns']
)

purchase_return_router_utilities = APIRouter(
    prefix='/purchase-returns-utilities',
    tags=['Purchase Returns Utilities'],)


@purchase_return_router.put("/{purchase_return_id}", response_model=PurchaseReturnResponse)
def update_purchase_return(
        purchase_return_id: int,
        purchase_return_data: PurchaseReturnCreate,
        db: Session = Depends(get_db)
):
    repo = PurchaseReturnRepository(db)

    # Validate original purchase
    original_purchase = repo.get_original_purchase(purchase_return_data.original_purchase_id)
    if not original_purchase:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original purchase not found")

    # Get or create/update PurchaseReturn
    try:
        purchase_return = repo.update_purchase_return(purchase_return_id, purchase_return_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    # Update details if provided
    if purchase_return_data.purchase_return_details:
        repo.update_purchase_return_details(purchase_return.id, purchase_return_data.purchase_return_details)

    # Commit changes
    db.commit()
    db.refresh(purchase_return)

    return purchase_return

@purchase_return_router.post("/", response_model=PurchaseReturnResponse)
def create_purchase_return(
        purchase_return_data: PurchaseReturnCreate,
        db: Session = Depends(get_db)
):
    repo = PurchaseReturnRepository(db)

    existing_purchase_return = repo.get_existing_purchase_return(purchase_return_data.original_purchase_id)
    if existing_purchase_return:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A purchase return for this original purchase already exists"
        )

    original_purchase = db.query(Purchase).filter(Purchase.id == purchase_return_data.original_purchase_id).first()
    if not original_purchase:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original purchase not found")

    # Check if the supplier exists
    if original_purchase.supplier_id:
        supplier_exists = db.query(Supplier).filter(Supplier.id == original_purchase.supplier_id).first()
        if not supplier_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    # Check if the processed_by employee exists
    if purchase_return_data.processed_by:
        employee_exists = db.query(Employee).filter(Employee.id == purchase_return_data.processed_by).first()
        if not employee_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Processed by employee not found")

    original_purchase_details = {
        detail.product_id: detail for detail in original_purchase.purchase_details
    }

    new_purchase_return = repo.create_purchase_return(purchase_return_data, original_purchase)

    # Step 2: Calculate total amount and add PurchaseReturnDetail entries
    total_amount = Decimal(0)
    for detail_data in purchase_return_data.purchase_return_details:
        original_detail = original_purchase_details.get(detail_data.product_id)
        if not original_detail:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product ID {detail_data.product_id} is not part of the original purchase"
            )
        quantity_returned = Decimal(detail_data.quantity_returned)
        unit_price = Decimal(original_detail.unit_price)
        item_discount = original_detail.item_discount or Decimal(0)

        # Check that the returned quantity does not exceed the original quantity
        if quantity_returned > original_detail.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Returned quantity {quantity_returned} exceeds the original quantity {original_detail.quantity} for product ID {detail_data.product_id}"
            )
        if unit_price > original_detail.unit_price:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unit price {unit_price} exceeds the original unit price {original_detail.unit_price} for product ID {detail_data.product_id}"
            )

        sub_total = quantity_returned * unit_price - item_discount
        total_amount += sub_total
        repo.add_purchase_return_detail(new_purchase_return.id, detail_data, sub_total, item_discount, unit_price)

    # Step 3: Update the total_amount of PurchaseReturn and commit
    repo.update_purchase_return_total(new_purchase_return, total_amount)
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


@purchase_return_router.get("/{return_id}", response_model=PurchaseReturnResponse, status_code=status.HTTP_200_OK)
def get_purchase_return_by_id(
        return_id: int,
        db: Session = Depends(get_db)
):
    # Query the database for the purchase return by ID
    purchase_return = db.query(PurchaseReturn).filter(PurchaseReturn.id == return_id).first()

    # If not found, raise a 404 error
    if not purchase_return:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase return not found")

    return purchase_return

@purchase_return_router.delete("/{purchase_return_id}", response_model=PurchaseReturnResponse)
def delete_purchase_return(
        purchase_return_id: int,
        db: Session = Depends(get_db)
):
    repo = PurchaseReturnRepository(db)

    # Step 1: Retrieve the PurchaseReturn to ensure it exists
    purchase_return = repo.get_purchase_return_by_id(purchase_return_id)
    if not purchase_return:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase return not found"
        )

    # Step 2: Delete all associated PurchaseReturnDetails
    repo.delete_purchase_return_details(purchase_return_id)

    # Step 3: Delete the PurchaseReturn itself
    repo.delete_purchase_return(purchase_return)

    return purchase_return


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