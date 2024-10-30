from fastapi import APIRouter
from typing import List

from app.database.database import get_db
from app.models.sales_quotation.sales_qutation import SalesQuotation, SalesQuotationDetail, SalesQuotationStatus
from app.repositories.sales_qutation.repository import SalesQuotationRepository
from app.schemas.sales_qutation.schema import SalesQuotationResponse, SalesQuotationCreate, SalesQuotationDetailResponse

sales_quotations_router = APIRouter(
    prefix="/sales_quotations",
    tags=["Sales Quotations"]
)

from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session

@sales_quotations_router.post("/", response_model=SalesQuotationResponse, status_code=status.HTTP_201_CREATED)
def create_sales_quotation(quotation: SalesQuotationCreate, db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.create_sales_quotation(quotation)

@sales_quotations_router.get("/", response_model=List[SalesQuotationResponse])
def get_sales_quotations(db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.get_sales_quotations()

@sales_quotations_router.get("/{quotation_id}", response_model=SalesQuotationResponse)
def get_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.get_sales_quotation(quotation_id)


@sales_quotations_router.delete("/{quotation_id}", response_model=SalesQuotationResponse)
def delete_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    # Fetch the sales quotation with its details
    db_quotation = db.query(SalesQuotation).filter(SalesQuotation.id == quotation_id).first()
    if not db_quotation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales quotation not found")

    # Fetch associated details
    quotation_details = db.query(SalesQuotationDetail).filter(SalesQuotationDetail.sales_quotation_id == quotation_id).all()

    # Prepare the response data before deletion
    response_data = SalesQuotationResponse(
        id=db_quotation.id,
        sales_quotation_number=db_quotation.sales_quotation_number,
        reference_number=db_quotation.reference_number,
        customer_id=db_quotation.customer_id,
        description=db_quotation.description,
        date=db_quotation.date,
        sales_quotation_status=db_quotation.sales_quotation_status.value,
        sales_quotation_details=[SalesQuotationDetailResponse(
            id=detail.id,
            product_id=detail.product_id,
            quantity=detail.quantity,
            unit_price=detail.unit_price,
            sub_total=detail.sub_total,
            item_discount=detail.item_discount
        ) for detail in quotation_details]
    )

    # Delete associated details
    db.query(SalesQuotationDetail).filter(SalesQuotationDetail.sales_quotation_id == quotation_id).delete(synchronize_session=False)

    # Delete the sales quotation
    db.delete(db_quotation)
    db.commit()

    # Return the deleted content
    return response_data


@sales_quotations_router.put("/{quotation_id}", response_model=SalesQuotationResponse)
def update_sales_quotation(quotation_id: int, quotation: SalesQuotationCreate, db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.update_sales_quotation(quotation_id, quotation)