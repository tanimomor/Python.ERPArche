from abc import ABC, abstractmethod

# Define the repository interface
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from datetime import datetime
from ...models.leave_years.leave_years import LeaveYear
from ...schemas.leave_years.schemas import LeaveYearCreate

class LeaveYearRepository:
    def __init__(self, db: Session):
        self.db = db

    # Check for overlapping leave years
    def check_for_overlap(self, start_date: datetime, end_date: datetime, leave_year_id: int = None):
        query = self.db.query(LeaveYear)
        if leave_year_id:
            query = query.filter(LeaveYear.id != leave_year_id)
            
        query = query.filter(
            or_(
                # Case 1: New leave year starts during an existing leave year
                and_(
                    LeaveYear.start_date <= start_date,
                    LeaveYear.end_date >= start_date
                ),
                # Case 2: New leave year ends during an existing leave year
                and_(
                    LeaveYear.start_date <= end_date,
                    LeaveYear.end_date >= end_date
                ),
                # Case 3: New leave year is contained within an existing leave year
                and_(
                    LeaveYear.start_date >= start_date,
                    LeaveYear.end_date <= end_date
                ),
                # Case 4: New leave year fully encompasses an existing leave year
                and_(
                    LeaveYear.start_date <= start_date,
                    LeaveYear.end_date >= end_date
                )
            )
        )


        return query.first() is not None
    

    # Create a new leave year
    def create_leave_year(self, leave_year_data: LeaveYearCreate):
        leave_year_data.start_date= f"{leave_year_data.start_date} 00:00:00"
        leave_year_data.end_date= f"{leave_year_data.end_date} 23:59:59"
        db_leave_year = LeaveYear(
            start_date=leave_year_data.start_date,
            end_date=leave_year_data.end_date
        )
        self.db.add(db_leave_year)
        self.db.commit()
        self.db.refresh(db_leave_year)
        return db_leave_year

    # Update an existing leave year
    def update_leave_year(self, leave_year_id: int, leave_year_data: LeaveYearCreate):
        db_leave_year = self.db.query(LeaveYear).filter(LeaveYear.id == leave_year_id).first()
        if db_leave_year:
            db_leave_year.start_date = leave_year_data.start_date
            db_leave_year.end_date = leave_year_data.end_date
            self.db.commit()
            self.db.refresh(db_leave_year)
            return db_leave_year
        return None

    # Delete a leave year
    def delete_leave_year(self, leave_year_id: int):
        db_leave_year = self.db.query(LeaveYear).filter(LeaveYear.id == leave_year_id).first()
        if db_leave_year:
            self.db.delete(db_leave_year)
            self.db.commit()
            return True
        return False
    
    def get_by_id(self, leave_year_id: int):
        return self.db.query(LeaveYear).filter(LeaveYear.id == leave_year_id).first()
    
    def get_all(self):
        return self.db.query(LeaveYear).all()