from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.schemas.financial_years.schemas import FinancialYearCreate, FinancialYearResponse
from ...repositories.financial_years.repository import FinancialYearRepository
from ...database.database import get_db

router = APIRouter()

# Dependency to inject repository
def get_financial_year_repository(db: Session = Depends(get_db)):
    return FinancialYearRepository(db)

# Create financial Year
@router.post("/financial_years/", response_model=FinancialYearResponse, tags=["Financial Years"])
async def create_financial_year(financial_year: FinancialYearCreate, 
                            financial_year_repo: FinancialYearRepository = Depends(get_financial_year_repository)):
    # Check for overlapping financial years
    if financial_year_repo.check_for_overlap(financial_year.start_date, financial_year.end_date):
        raise HTTPException(status_code=400, detail="The specified financial year overlaps with an existing financial year.")
    
    # Create financial year
    db_financial_year = financial_year_repo.create_financial_year(financial_year)
    return db_financial_year

# Update financial Year
@router.put("/financial_years/{financial_year_id}", response_model=FinancialYearResponse, tags=["Financial Years"])
async def update_financial_year(financial_year_id: int, financial_year: FinancialYearCreate,
                            financial_year_repo: FinancialYearRepository = Depends(get_financial_year_repository)):
    # Check if the financial year exists
    existing_financial_year = financial_year_repo.update_financial_year(financial_year_id, financial_year)
    if not existing_financial_year:
        raise HTTPException(status_code=404, detail="financial year not found.")
    
    # Check for overlapping financial years
    if financial_year_repo.check_for_overlap(financial_year.start_date, financial_year.end_date, financial_year_id=financial_year_id):
        raise HTTPException(status_code=400, detail="The specified financial year overlaps with an existing financial year.")

    # Update financial year
    return existing_financial_year

# Delete financial Year
@router.delete("/financial_years/{financial_year_id}", tags=["Financial Years"])
async def delete_financial_year(financial_year_id: int, 
                            financial_year_repo: FinancialYearRepository = Depends(get_financial_year_repository)):
    # Check if the financial year exists
    success = financial_year_repo.delete_financial_year(financial_year_id)
    if not success:
        raise HTTPException(status_code=404, detail="financial year not found.")
    
    return {"message": "financial year deleted successfully"}

@router.get("/financial_years/{financial_year_id}", response_model=FinancialYearResponse, tags=["Financial Years"])
async def read_financial_year(financial_year_id: int, repository: FinancialYearRepository = Depends(get_financial_year_repository)):
    existing_financial_year = repository.get_by_id(financial_year_id)
    if existing_financial_year is None:
        raise HTTPException(status_code=404, detail="financial year not found")
    return existing_financial_year

@router.get("/financial_years/", response_model=List[FinancialYearResponse], tags=["Financial Years"])
async def get_all_financial_years(repository: FinancialYearRepository = Depends(get_financial_year_repository)):
    financial_years = repository.get_all()
    if not financial_years:
        raise HTTPException(status_code=404, detail="No financial year found")
    return financial_years
