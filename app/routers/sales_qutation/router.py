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

@sales_quotations_router.put("/{quotation_id}", response_model=SalesQuotationResponse)
def update_sales_quotation(quotation_id: int, quotation: SalesQuotationCreate, db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.update_sales_quotation(quotation_id, quotation)


@sales_quotations_router.delete("/{quotation_id}", response_model=SalesQuotationResponse)
def delete_sales_quotation(quotation_id: int, db: Session = Depends(get_db)):
    repository = SalesQuotationRepository(db)
    return repository.delete_sales_quotation(quotation_id)