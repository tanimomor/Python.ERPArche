from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import datetime, date


class PublicHolidayCreate(BaseModel):
    name: str = Field(..., example='Independence Day') 
    holiday_date: date = Field(..., example='2023-03-26') 

    @model_validator(mode='before')
    def validate_dates(cls, values):
        format_string = "%Y-%m-%d"
        holiday_date = datetime.strptime(values.get("holiday_date"), format_string)
        now = datetime.now()

        # Check if start date is in the past
        if holiday_date < now:
            raise ValueError("Holiday Date cannot be in the past.")
        
        # Check if end date is within one year of start date
        return values

    class Config:
        orm_mode = True

class PublicHolidayResponse(BaseModel):
    id: int
    name: str
    date: datetime
    class Config:
        orm_mode = True
