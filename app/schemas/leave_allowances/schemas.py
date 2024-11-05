from pydantic import BaseModel
from typing import List, Optional


# Base schema for LeaveType
class LeaveTypeBase(BaseModel):
    name: str  # Name of the leave type
    description: Optional[str] = None  # Optional description field


# Schema for creating a new LeaveType
class LeaveTypeCreate(LeaveTypeBase):
    pass


class LeaveTypeSchemaUpdate(LeaveTypeBase):
    id: int  # ID of the leave type
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True  # For Pydantic v2, allows ORM support

# Schema for returning LeaveType details, including related allowances
class LeaveTypeSchema(LeaveTypeBase):
    id: int  # ID of the leave type
    allowances: List["LeaveAllowanceSchema"] = []  # Link to related allowances

    class Config:
        from_attributes = True  # For Pydantic v2, allows ORM support


class LeaveTypeSchemaOutput(LeaveTypeBase):
    id: int  # ID of the leave type

    # class Config:
    #     from_attributes = True  # For Pydantic v2, allows ORM support




# Base schema for LeaveAllowance
class LeaveAllowanceBase(BaseModel):
    leave_type_id: int  # ID of the associated leave type
    allowance: str  # Allowance amount as a string
    who: Optional[str] = None  # Optional field for who can use this leave


# Schema for creating a new LeaveAllowance
class LeaveAllowanceCreate(LeaveAllowanceBase):
    pass


# Schema for returning LeaveAllowance details
class LeaveAllowanceSchemaS(LeaveAllowanceBase):
    id: int  # ID of the leave allowance

    class Config:
        from_attributes = True  # For Pydantic v2, allows ORM support

# Schema for updating a LeaveType
class LeaveTypeUpdate(BaseModel):
    name: Optional[str]  # Name of the leave type
    description: Optional[str] = None  # Optional description field

# In schema/leave_allowances.py
class LeaveAllowanceSchema(BaseModel):
    leave_type_name: str  # Include leave_type name
    allowance: str
    who: Optional[str] = None  # Optional field for who can use this leave
    id: int  # ID of the leave allowance

    class Config:
        from_attributes = True  # For Pydantic v2, allows ORM support


# class LeaveAllowanceSchemaUpdate(BaseModel):
#     leave_type_name: int  # Include leave_type name
#     allowance: str
#     who: Optional[str] = None  # Optional field for who can use this leave
#     id: int  # ID of the leave allowance
#
#     class Config:
#         from_attributes = True  # For Pydantic v2, allows ORM support


class LeaveAllowanceUpdate(BaseModel):
    leave_type_id: Optional[int] = None  # Optional leave type ID update
    allowance: Optional[str] = None      # Optional allowance update
    who: Optional[str] = None            # Optional 'who' update

    class Config:
        orm_mode = True