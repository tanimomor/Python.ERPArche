from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database.database import SessionLocal
from app.models.leave_allowance.leave_allowance import LeaveAllowance, LeaveType
from app.schemas.leave_allowance.leave_allowance import LeaveTypeCreate, LeaveTypeSchema, LeaveAllowanceCreate, LeaveAllowanceSchema, \
    LeaveTypeUpdate, LeaveAllowanceSchemaS, LeaveTypeSchemaOutput, LeaveTypeSchemaUpdate

# router = APIRouter(prefix="/Leave",tags=["Leave Allowance"])  # Create a new API router
router = APIRouter()  # Create a new API router


# Dependency that provides a database session
def get_db():
    db = SessionLocal()  # Create a new session
    try:
        yield db  # Provide the session to the caller
    finally:
        db.close()  # Ensure the session is closed after use


# Create a new Leave Type
@router.post("/leave_types/", response_model=LeaveTypeSchema)  # Use Pydantic schema for response
def create_leave_type(leave_type: LeaveTypeCreate, db: Session = Depends(get_db)):
    db_leave_type = LeaveType(**leave_type.dict())  # Create a new LeaveType instance
    db.add(db_leave_type)  # Add the new leave type to the session
    db.commit()  # Commit the session to save changes to the database
    db.refresh(db_leave_type)  # Refresh to get the generated ID
    return db_leave_type  # Return the newly created leave type as a Pydantic model



@router.put("/leave_types/{leave_type_id}", response_model=LeaveTypeSchemaUpdate)  # Use Pydantic schema for response
def edit_leave_type(leave_type_id: int, leave_type_update: LeaveTypeUpdate, db: Session = Depends(get_db)):
    leave_type = db.query(LeaveType).filter(LeaveType.id == leave_type_id).first()

    if not leave_type:
        raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if not found

    # Check if the leave type is not fixed (i.e., not "Annual Leave" or "Sick Leave")
    if leave_type.name in ["Annual Leave", "Sick Leave"]:
        raise HTTPException(status_code=400, detail="Cannot edit fixed leave types")  # Block editing

    # Update the leave type's fields if provided
    if leave_type_update.name is not None:
        leave_type.name = leave_type_update.name
    if leave_type_update.description is not None:
        leave_type.description = leave_type_update.description

    db.commit()  # Commit the session to save changes to the database
    db.refresh(leave_type)  # Refresh to get updated values
    return leave_type  # Return the updated leave type as a Pydantic model


# Create a new Leave Allowance
@router.post("/leave_allowances/", response_model=LeaveAllowanceSchemaS)  # Use Pydantic schema for response
def create_leave_allowance(leave_allowance: LeaveAllowanceCreate, db: Session = Depends(get_db)):
    # Check if the specified leave type exists
    leave_type = db.query(LeaveType).filter(LeaveType.id == leave_allowance.leave_type_id).first()

    if not leave_type:
        raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if not found
    db_leave_allowance = LeaveAllowance(**leave_allowance.dict())  # Create a new LeaveAllowance instance
    db.add(db_leave_allowance)  # Add the new leave allowance to the session
    db.commit()  # Commit the session to save changes to the database
    db.refresh(db_leave_allowance)  # Refresh to get the generated ID
    return db_leave_allowance  # Return the newly created leave allowance as a Pydantic model


# Get Leave Types with Pagination
@router.get("/leave_types/", response_model=List[LeaveTypeSchemaOutput])  # Use Pydantic schema for response
def get_leave_types(skip: int = Query(0), limit: int = Query(10), db: Session = Depends(get_db)):
    # Query the database for leave types with pagination
    print(skip,limit)
    leave_types = db.query(LeaveType).offset(skip).limit(limit).all()
    return leave_types


@router.get("/leave_allowances/", response_model=List[LeaveAllowanceSchema])
def get_all_leave_allowances(skip: int = Query(0), limit: int = Query(10), db: Session = Depends(get_db)):
    allowances = (
        db.query(LeaveAllowance)
        .options(joinedload(LeaveAllowance.leave_type))  # Load the leave_type relationship
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Construct the response list with the desired structure
    response = [
        {
            "leave_type_name": allowance.leave_type.name,  # Get the leave type name
            "allowance": allowance.allowance,
            "who": allowance.who,
            "id": allowance.id
        }
        for allowance in allowances
    ]

    return response



# Delete a Leave Allowance
@router.delete("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchema)
def delete_leave_allowance(leave_allowance_id: int, db: Session = Depends(get_db)):
    # Get the leave allowance to delete, including its associated leave type
    leave_allowance = db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()

    if not leave_allowance:
        raise HTTPException(status_code=404, detail="LeaveAllowance not found")  # Raise an error if not found

    # Retrieve the associated leave type directly via relationship if set up, otherwise query for it
    leave_type = leave_allowance.leave_type or db.query(LeaveType).filter(LeaveType.id == leave_allowance.leave_type_id).first()

    if leave_type is None:
        raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if leave type is not found

    # Block deletion if the leave type is either Annual Leave or Sick Leave
    if leave_type.name in ["Annual Leave", "Sick Leave"]:
        raise HTTPException(status_code=400, detail="Deletion not allowed for Annual Leave or Sick Leave")

    # Proceed to delete the leave allowance
    db.delete(leave_allowance)
    db.commit()  # Commit the session to save changes to the database
    return leave_allowance  # Return the deleted leave allowance as a Pydantic model



