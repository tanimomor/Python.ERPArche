from abc import ABC, abstractmethod

# Define the repository interface
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from datetime import datetime
from ...models.financial_years.financial_years import FinancialYear
from ...schemas.financial_years.schemas import FinancialYearCreate

class FinancialYearRepository:
    def __init__(self, db: Session):
        self.db = db

    # Check for overlapping financial years
    def check_for_overlap(self, start_date: datetime, end_date: datetime, financial_year_id: int = None):
        query = self.db.query(FinancialYear)
        if financial_year_id:
            query = query.filter(FinancialYear.id != financial_year_id)
            
        query = query.filter(
            or_(
                # Case 1: New financial year starts during an existing financial year
                and_(
                    FinancialYear.start_date <= start_date,
                    FinancialYear.end_date >= start_date
                ),
                # Case 2: New financial year ends during an existing financial year
                and_(
                    FinancialYear.start_date <= end_date,
                    FinancialYear.end_date >= end_date
                ),
                # Case 3: New financial year is contained within an existing financial year
                and_(
                    FinancialYear.start_date >= start_date,
                    FinancialYear.end_date <= end_date
                ),
                # Case 4: New financial year fully encompasses an existing financial year
                and_(
                    FinancialYear.start_date <= start_date,
                    FinancialYear.end_date >= end_date
                )
            )
        )


        return query.first() is not None
    

    # Create a new financial year
    def create_financial_year(self, financial_year_data: FinancialYearCreate):
        financial_year_data.start_date= f"{financial_year_data.start_date} 00:00:00"
        financial_year_data.end_date= f"{financial_year_data.end_date} 23:59:59"
        
        db_financial_year = FinancialYear(
            start_date=financial_year_data.start_date,
            end_date=financial_year_data.end_date
        )
        self.db.add(db_financial_year)
        self.db.commit()
        self.db.refresh(db_financial_year)
        return db_financial_year

    # Update an existing financial year
    def update_financial_year(self, financial_year_id: int, financial_year_data: FinancialYearCreate):
        db_financial_year = self.db.query(FinancialYear).filter(FinancialYear.id == financial_year_id).first()
        if db_financial_year:
            db_financial_year.start_date = financial_year_data.start_date
            db_financial_year.end_date = financial_year_data.end_date
            self.db.commit()
            self.db.refresh(db_financial_year)
            return db_financial_year
        return None

    # Delete a financial year
    def delete_financial_year(self, financial_year_id: int):
        db_financial_year = self.db.query(FinancialYear).filter(FinancialYear.id == financial_year_id).first()
        if db_financial_year:
            self.db.delete(db_financial_year)
            self.db.commit()
            return True
        return False
    
    def get_by_id(self, financial_year_id: int):
        return self.db.query(FinancialYear).filter(FinancialYear.id == financial_year_id).first()
    
    def get_all(self):
        return self.db.query(FinancialYear).all()