from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.public_holidays import PublicHoliday
from app.schemas.public_holidays.schemas import PublicHolidayCreate, PublicHolidayResponse
from app.repository.public_holidays.repository import PublicHolidayRepository
from ...database.database import get_db

router = APIRouter(
    prefix="/public-holidays",
    tags=["Public Holidays"],
)

# Dependency to inject the database session
def get_public_holiday_repository(db: Session = Depends(get_db)) -> PublicHolidayRepository:
    return PublicHolidayRepository(db)


@router.post("/", response_model=PublicHolidayResponse)
def create_public_holiday(public_holiday: PublicHolidayCreate, public_holiday_repo: PublicHolidayRepository = Depends(get_public_holiday_repository)):
    """
    Creates a new public holiday.
    """
    if public_holiday_repo.check_unique_date(public_holiday.holiday_date):
        db_holiday = public_holiday_repo.create(public_holiday)

        return db_holiday
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Public holiday already exists for that date.")


@router.get("/{holiday_id}", response_model=PublicHolidayResponse)
def get_public_holiday(holiday_id: int, public_holiday_repo: PublicHolidayRepository = Depends(get_public_holiday_repository)):
    """
    Retrieves a public holiday by its ID.
    """
    db_holiday = public_holiday_repo.get(holiday_id)
    if not db_holiday:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Public holiday not found.")
    return db_holiday


@router.get("/", response_model=list[PublicHolidayResponse])
def get_all_public_holidays(public_holiday_repo: PublicHolidayRepository = Depends(get_public_holiday_repository)):
    """
    Retrieves all public holidays.
    """
    return public_holiday_repo.get_all()


@router.put("/{holiday_id}", response_model=PublicHolidayResponse)
def update_public_holiday(holiday_id: int, public_holiday: PublicHolidayCreate, public_holiday_repo: PublicHolidayRepository = Depends(get_public_holiday_repository)):
    """
    Updates an existing public holiday.
    """
    db_holiday = public_holiday_repo.update(holiday_id, public_holiday)
    if not db_holiday:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Public holiday not found.")
    return db_holiday


@router.delete("/{holiday_id}")
def delete_public_holiday(holiday_id: int, public_holiday_repo: PublicHolidayRepository = Depends(get_public_holiday_repository)):
    """
    Deletes a public holiday by its ID.
    """
    success = public_holiday_repo.delete(holiday_id)
    if not success:
        raise HTTPException(status_code=404, detail="Holiday not found.")
    return {"message": "Holiday deleted successfully"}