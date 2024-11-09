from typing import Union
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database.database import SessionLocal
from app.schemas.leave_allowances.schemas import (
    LeaveTypeCreate, LeaveTypeSchema, LeaveAllowanceCreate,
    LeaveAllowanceSchemaS, LeaveTypeSchemaOutput, LeaveTypeUpdate, LeaveAllowanceSchema
)
from app.repositories.leave_allowances.repository import LeaveTypeRepository, LeaveAllowanceRepository


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/leave_types/", response_model=LeaveTypeSchema,tags=['Leave Type'])
def create_leave_type(leave_type: LeaveTypeCreate, db: Session = Depends(get_db)):
    repo = LeaveTypeRepository(db)
    return repo.create(leave_type)

@router.get("/leave_types/", response_model=Union[LeaveTypeSchemaOutput, List[LeaveTypeSchemaOutput]],
            tags=['Leave Type'])
def get_leave_types(
        id: int = Query(None),  # Optional parameter to fetch by id
        skip: int = Query(0, ge=0),  # Ensure skip is non-negative
        limit: int = Query(10, gt=0),  # Ensure limit is positive
        db: Session = Depends(get_db)
):
    repo = LeaveTypeRepository(db)

    if id is not None:
        # Fetch the specific leave type by id
        leave_type = repo.get_by_id(id)
        if leave_type is None:
            raise HTTPException(status_code=404, detail="Leave type not found")
        return leave_type

    # Fetch all leave types with pagination if no id is provided
    return repo.get_all(skip, limit)

@router.put("/leave_types/{leave_type_id}", response_model=LeaveTypeSchemaOutput,tags=['Leave Type'])
def edit_leave_type(leave_type_id: int, leave_type_update: LeaveTypeUpdate, db: Session = Depends(get_db)):
    repo = LeaveTypeRepository(db)
    leave_type = repo.get(leave_type_id)
    if not leave_type:
        raise HTTPException(status_code=404, detail="LeaveType not found")
    if leave_type.name in ["Annual Leave", "Sick Leave"]:
        raise HTTPException(status_code=400, detail="Cannot edit fixed leave types")
    return repo.update(leave_type_id, leave_type_update)

@router.post("/leave_allowances/", response_model=LeaveAllowanceSchemaS, tags=['Leave Allowance'])
def create_leave_allowance(leave_allowance: LeaveAllowanceCreate, db: Session = Depends(get_db)):
    repo = LeaveAllowanceRepository(db)
    leave_type_repo = LeaveTypeRepository(db)
    if not leave_type_repo.get(leave_allowance.leave_type_id):
        raise HTTPException(status_code=404, detail="LeaveType not found")
    return repo.create(leave_allowance)



@router.get("/leave_allowances/", response_model=Union[LeaveAllowanceSchema, List[LeaveAllowanceSchema]],
            tags=['Leave Allowance'])
def get_all_leave_allowances(
        id: int = Query(None),  # Optional parameter to fetch by id
        skip: int = Query(0, ge=0),  # Ensure skip is non-negative
        limit: int = Query(10, gt=0),  # Ensure limit is positive
        db: Session = Depends(get_db)
):
    repo = LeaveAllowanceRepository(db)

    if id is not None:
        # Fetch the specific leave allowance by id
        allowance = repo.get_by_id(id)
        if allowance is None:
            raise HTTPException(status_code=404, detail="Leave allowance not found")
        return allowance

    # Fetch all leave allowances with pagination if no id is provided
    return repo.get_all(skip, limit)

@router.delete("/leave_types/{leave_type_id}", response_model=LeaveTypeSchemaOutput, tags=['Leave Type'])
def delete_leave_type(leave_type_id: int, db: Session = Depends(get_db)) -> LeaveTypeSchemaOutput:
    repo = LeaveTypeRepository(db)

    # Check if the leave type exists
    leave_type = repo.get(leave_type_id)
    if not leave_type:
        raise HTTPException(status_code=404, detail="LeaveType not found")

    # Check if the leave type is being used as a foreign key in the leave_allowances table
    if repo.is_used_as_foreign_key(leave_type_id):
        raise HTTPException(status_code=400, detail="Leave type is occupied in leave_allowances table and cannot be deleted")

    # Perform the delete operation
    try:
        repo.delete(leave_type_id)
        return leave_type  # Return the deleted leave type details
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.put("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchemaS, tags=['Leave Allowance'])
def update_leave_allowance(
    leave_allowance_id: int,leave_allowance_update: LeaveAllowanceCreate,db: Session = Depends(get_db)):
    repo = LeaveAllowanceRepository(db)
    return repo.update(leave_allowance_id, leave_allowance_update)


@router.delete("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchema, tags=['Leave Allowance'])
def delete_leave_allowance(leave_allowance_id: int, db: Session = Depends(get_db)):
    repo = LeaveAllowanceRepository(db)

    # Get the leave allowance and associated leave type
    leave_allowance = repo.get_leave_allowance(leave_allowance_id)
    leave_type = leave_allowance.leave_type or repo.get_leave_type(leave_allowance.leave_type_id)

    # Block deletion for protected leave types
    if leave_type.name in ["Annual Leave", "Sick Leave"]:
        raise HTTPException(status_code=400, detail="Deletion not allowed for Annual Leave or Sick Leave")

    # Proceed with deletion
    repo.delete_leave_allowance(leave_allowance)
    return leave_allowance

