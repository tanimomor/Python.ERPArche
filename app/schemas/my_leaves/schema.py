from datetime import datetime
from pydantic import BaseModel, Field, validator, field_validator
from typing import Optional

class LeaveTypeBase(BaseModel):
    name: str
    description: Optional[str] = None

class LeaveTypeCreate(LeaveTypeBase):
    pass

class LeaveTypeResponse(LeaveTypeBase):
    id: int

    class Config:
        orm_mode = True

class MyLeaveBase(BaseModel):
    start_date: datetime = Field(..., description="Date when leave starts (must be in the future)")
    end_date: datetime = Field(..., description="Date when leave ends (must be after start date)")
    leave_type_id: int = Field(..., description="ID of the leave type (required)")

class MyLeaveCreate(MyLeaveBase):
    pass

class MyLeaveResponse(MyLeaveBase):
    id: int
    leave_type: LeaveTypeResponse  # Nested relationship with LeaveType
    time_off: Optional[float] = Field(0.0, description="Calculated based on start and end dates")

    class Config:
        orm_mode = True
