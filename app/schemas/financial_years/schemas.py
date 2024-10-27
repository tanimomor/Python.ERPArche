from pydantic import BaseModel, model_validator, ValidationError
from datetime import datetime, timedelta, date


class FinancialYear(BaseModel):
    start_date: date
    end_date: date

class FinancialYearCreate(BaseModel):
    start_date: date
    end_date: date
    # Validation using Pydantic root_validator
    @model_validator(mode='before')
    def validate_dates(cls, values):
    
        format_string = "%Y-%m-%d"
        start_date = datetime.strptime(values.get("start_date"), format_string)
        end_date = datetime.strptime(values.get("end_date"), format_string)
        
        current_year = datetime.now().year
        now = datetime.now()

        # Check if start date is in the past
        if start_date < now:
            raise ValueError("Start date cannot be in the past.")
        
        
        if start_date > end_date:
            raise ValueError("End date must be greater than than Start Date")
        
        # Check if end date is within one year of start date
        max_end_date = start_date + timedelta(days=365)
        if end_date > max_end_date:
            raise ValueError("End date cannot exceed one year from the start date.")
        return values

    class Config:
        orm_mode = True

class FinancialYearResponse(BaseModel):
    id: int
    start_date: datetime
    end_date: datetime
    class Config:
        orm_mode = True