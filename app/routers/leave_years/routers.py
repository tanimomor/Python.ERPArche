from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Annotated
from app.schemas.leave_years.schemas import LeaveYearCreate, LeaveYearResponse
from ...repositories.leave_years.repository import LeaveYearRepository
from ...database.database import get_db

router = APIRouter()

# Dependency to inject repository
def get_leave_year_repository(db: Session = Depends(get_db)):
    return LeaveYearRepository(db)

# Create Leave Year
@router.post("/leave_years/", response_model=LeaveYearResponse, tags=["Leave Years"])
async def create_leave_year(leave_year: LeaveYearCreate, 
                            leave_year_repo: LeaveYearRepository = Depends(get_leave_year_repository)):
    # Check for overlapping leave years
    if leave_year_repo.check_for_overlap(leave_year.start_date, leave_year.end_date):
        raise HTTPException(status_code=400, detail="The specified leave year overlaps with an existing leave year.")
    
    # Create leave year
    db_leave_year = leave_year_repo.create_leave_year(leave_year)
    return db_leave_year

# Update Leave Year
@router.put("/leave_years/{leave_year_id}", response_model=LeaveYearResponse, tags=["Leave Years"])
async def update_leave_year(leave_year_id: int, leave_year: LeaveYearCreate,
                            leave_year_repo: LeaveYearRepository = Depends(get_leave_year_repository)):
    # Check if the leave year exists
    existing_leave_year = leave_year_repo.update_leave_year(leave_year_id, leave_year)
    if not existing_leave_year:
        raise HTTPException(status_code=404, detail="Leave year not found.")
    
    # Check for overlapping leave years
    if leave_year_repo.check_for_overlap(leave_year.start_date, leave_year.end_date, leave_year_id=leave_year_id):
        raise HTTPException(status_code=400, detail="The specified leave year overlaps with an existing leave year.")

    # Update leave year
    return existing_leave_year

# Delete Leave Year
@router.delete("/leave_years/{leave_year_id}", tags=["Leave Years"])
async def delete_leave_year(leave_year_id: int, 
                            leave_year_repo: LeaveYearRepository = Depends(get_leave_year_repository)):
    # Check if the leave year exists
    success = leave_year_repo.delete_leave_year(leave_year_id)
    if not success:
        raise HTTPException(status_code=404, detail="Leave year not found.")
    
    return {"message": "Leave year deleted successfully"}

@router.get("/leave_years/{leave_year_id}", response_model=LeaveYearResponse, tags=["Leave Years"])
async def read_leave_year(leave_year_id: int, repository: LeaveYearRepository = Depends(get_leave_year_repository)):
    existing_leave_year = repository.get_by_id(leave_year_id)
    if existing_leave_year is None:
        raise HTTPException(status_code=404, detail="Leave year not found")
    return existing_leave_year

@router.get("/leave_years/", response_model=List[LeaveYearResponse], tags=["Leave Years"])
async def get_all_leave_years(repository: LeaveYearRepository = Depends(get_leave_year_repository)):
    leave_years = repository.get_all()
    if not leave_years:
        raise HTTPException(status_code=404, detail="No Leave year found")
    return leave_years
