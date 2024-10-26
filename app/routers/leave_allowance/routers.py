# from fastapi import APIRouter, Depends, HTTPException, Query
# from sqlalchemy.orm import Session, joinedload
# from typing import List
# from app.database.database import SessionLocal
# from app.models.leave_allowance.leave_allowance import LeaveAllowance, LeaveType
# from app.schemas.leave_allowance.leave_allowance import LeaveTypeCreate, LeaveTypeSchema, LeaveAllowanceCreate, \
#     LeaveAllowanceSchema, \
#     LeaveTypeUpdate, LeaveAllowanceSchemaS, LeaveTypeSchemaOutput, LeaveTypeSchemaUpdate, LeaveAllowanceUpdate, \
#     LeaveAllowanceUpdate
#
# # router = APIRouter(prefix="/Leave",tags=["Leave Allowance"])  # Create a new API router
# router = APIRouter()  # Create a new API router
#
#
# # Dependency that provides a database session
# def get_db():
#     db = SessionLocal()  # Create a new session
#     try:
#         yield db  # Provide the session to the caller
#     finally:
#         db.close()  # Ensure the session is closed after use
#
#
# # Create a new Leave Type
# @router.post("/leave_types/", response_model=LeaveTypeSchema)  # Use Pydantic schema for response
# def create_leave_type(leave_type: LeaveTypeCreate, db: Session = Depends(get_db)):
#     db_leave_type = LeaveType(**leave_type.dict())  # Create a new LeaveType instance
#     db.add(db_leave_type)  # Add the new leave type to the session
#     db.commit()  # Commit the session to save changes to the database
#     db.refresh(db_leave_type)  # Refresh to get the generated ID
#     return db_leave_type  # Return the newly created leave type as a Pydantic model
#
#
# @router.put("/leave_types/{leave_type_id}", response_model=LeaveTypeSchemaUpdate)  # Use Pydantic schema for response
# def edit_leave_type(leave_type_id: int, leave_type_update: LeaveTypeUpdate, db: Session = Depends(get_db)):
#     leave_type = db.query(LeaveType).filter(LeaveType.id == leave_type_id).first()
#
#     if not leave_type:
#         raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if not found
#
#     # Check if the leave type is not fixed (i.e., not "Annual Leave" or "Sick Leave")
#     if leave_type.name in ["Annual Leave", "Sick Leave"]:
#         raise HTTPException(status_code=400, detail="Cannot edit fixed leave types")  # Block editing
#
#     # Update the leave type's fields if provided
#     if leave_type_update.name is not None:
#         leave_type.name = leave_type_update.name
#     if leave_type_update.description is not None:
#         leave_type.description = leave_type_update.description
#
#     db.commit()  # Commit the session to save changes to the database
#     db.refresh(leave_type)  # Refresh to get updated values
#     return leave_type  # Return the updated leave type as a Pydantic model
#
#
# # Create a new Leave Allowance
# @router.post("/leave_allowances/", response_model=LeaveAllowanceSchemaS)  # Use Pydantic schema for response
# def create_leave_allowance(leave_allowance: LeaveAllowanceCreate, db: Session = Depends(get_db)):
#     # Check if the specified leave type exists
#     leave_type = db.query(LeaveType).filter(LeaveType.id == leave_allowance.leave_type_id).first()
#
#     if not leave_type:
#         raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if not found
#     db_leave_allowance = LeaveAllowance(**leave_allowance.dict())  # Create a new LeaveAllowance instance
#     db.add(db_leave_allowance)  # Add the new leave allowance to the session
#     db.commit()  # Commit the session to save changes to the database
#     db.refresh(db_leave_allowance)  # Refresh to get the generated ID
#     return db_leave_allowance  # Return the newly created leave allowance as a Pydantic model
#
#
# # Get Leave Types with Pagination
# @router.get("/leave_types/", response_model=List[LeaveTypeSchemaOutput])  # Use Pydantic schema for response
# def get_leave_types(skip: int = Query(0), limit: int = Query(10), db: Session = Depends(get_db)):
#     # Query the database for leave types with pagination
#     print(skip, limit)
#     leave_types = db.query(LeaveType).offset(skip).limit(limit).all()
#     return leave_types
#
#
# @router.get("/leave_allowances/", response_model=List[LeaveAllowanceSchema])
# def get_all_leave_allowances(skip: int = Query(0), limit: int = Query(10), db: Session = Depends(get_db)):
#     allowances = (
#         db.query(LeaveAllowance)
#         .options(joinedload(LeaveAllowance.leave_type))  # Load the leave_type relationship
#         .offset(skip)
#         .limit(limit)
#         .all()
#     )
#
#     # Construct the response list with the desired structure
#     response = [
#         {
#             "leave_type_name": allowance.leave_type.name,  # Get the leave type name
#             "allowance": allowance.allowance,
#             "who": allowance.who,
#             "id": allowance.id
#         }
#         for allowance in allowances
#     ]
#
#     return response
#
#
# # Delete a Leave Allowance
# @router.delete("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchema)
# def delete_leave_allowance(leave_allowance_id: int, db: Session = Depends(get_db)):
#     # Get the leave allowance to delete, including its associated leave type
#     leave_allowance = db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
#
#     if not leave_allowance:
#         raise HTTPException(status_code=404, detail="LeaveAllowance not found")  # Raise an error if not found
#
#     # Retrieve the associated leave type directly via relationship if set up, otherwise query for it
#     leave_type = leave_allowance.leave_type or db.query(LeaveType).filter(
#         LeaveType.id == leave_allowance.leave_type_id).first()
#
#     if leave_type is None:
#         raise HTTPException(status_code=404, detail="LeaveType not found")  # Raise an error if leave type is not found
#
#     # Block deletion if the leave type is either Annual Leave or Sick Leave
#     if leave_type.name in ["Annual Leave", "Sick Leave"]:
#         raise HTTPException(status_code=400, detail="Deletion not allowed for Annual Leave or Sick Leave")
#
#     # Proceed to delete the leave allowance
#     db.delete(leave_allowance)
#     db.commit()  # Commit the session to save changes to the database
#     return leave_allowance  # Return the deleted leave allowance as a Pydantic model
#
#
# # Update Leave Allowance
# # # Update a Leave Allowance
# # @router.put("/leave_allowances/{leave_allowance_id}",
# #             response_model=LeaveAllowanceSchemaS)  # Use Pydantic schema for response
# # def update_leave_allowance(leave_allowance_id: int, leave_allowance_update: LeaveAllowanceUpdate,
# #                            db: Session = Depends(get_db)):
# #     # Retrieve the leave allowance to update
# #     leave_allowance = db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
# #
# #     if not leave_allowance:
# #         raise HTTPException(status_code=404, detail="LeaveAllowance not found")  # Raise an error if not found
# #
# #     # Check if the provided leave_type_id exists
# #     if leave_allowance_update.leave_type_id is not None:
# #         leave_type = db.query(LeaveType).filter(LeaveType.id == leave_allowance_update.leave_type_id).first()
# #         if not leave_type:
# #             raise HTTPException(status_code=404,
# #                                 detail="LeaveType not found")  # Raise an error if leave type doesn't exist
# #
# #         # Block updates if the new leave type is "Annual Leave" or "Sick Leave"
# #         if leave_type.name in ["Annual Leave", "Sick Leave"]:
# #             raise HTTPException(status_code=400, detail="Cannot assign Annual Leave or Sick Leave to leave allowances")
# #
# #         leave_allowance.leave_type_id = leave_allowance_update.leave_type_id  # Update leave_type_id if valid
# #
# #     # Update other leave allowance fields if provided
# #     if leave_allowance_update.allowance is not None:
# #         leave_allowance.allowance = leave_allowance_update.allowance
# #     if leave_allowance_update.who is not None:
# #         leave_allowance.who = leave_allowance_update.who
# #
# #     # Commit the changes to the database
# #     try:
# #         db.commit()
# #         db.refresh(leave_allowance)  # Refresh to get updated values
# #     except Exception as e:
# #         db.rollback()
# #         raise HTTPException(status_code=500, detail=str(e))  # Rollback and log any exception
# #
# #     return leave_allowance  # Return the updated leave allowance
#
# # Update a Leave Allowance
# @router.put("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchemaS)
# def update_leave_allowance(
#     leave_allowance_id: int,
#     leave_allowance_update: LeaveAllowanceCreate,  # Assuming you want to use the same schema for updates
#     db: Session = Depends(get_db)
# ):
#     # Fetch the leave allowance from the database
#     leave_allowance = db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
#
#     # If leave allowance is not found, raise a 404 exception
#     if not leave_allowance:
#         raise HTTPException(status_code=404, detail="LeaveAllowance not found")
#
#     # Check if leave_type_id is provided and if it needs to be updated
#     if leave_allowance_update.leave_type_id is not None:
#         # Fetch the leave type based on leave_type_id
#         leave_type = db.query(LeaveType).filter(LeaveType.id == leave_allowance_update.leave_type_id).first()
#
#         # If the leave type is not found, raise a 404 exception
#         if not leave_type:
#             raise HTTPException(status_code=404, detail="LeaveType not found")
#
#         # # Block updates if the leave type is "Annual Leave" or "Sick Leave"
#         # if leave_type.name in ["Annual Leave", "Sick Leave"]:
#         #     raise HTTPException(status_code=400, detail="Cannot assign Annual Leave or Sick Leave to leave allowances")
#
#         # Update the leave_type_id in leave_allowance
#         leave_allowance.leave_type_id = leave_allowance_update.leave_type_id
#
#     # Update other fields if provided in the request body
#     if leave_allowance_update.allowance is not None:
#         leave_allowance.allowance = leave_allowance_update.allowance
#
#     if leave_allowance_update.who is not None:
#         leave_allowance.who = leave_allowance_update.who
#
#     # Commit the updates to the database
#     try:
#         db.commit()
#         db.refresh(leave_allowance)  # Refresh the instance to get the latest values
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))  # Handle any database exceptions
#
#     return leave_allowance  # Return the updated LeaveAllowance instance


from typing import Union
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database.database import SessionLocal
from app.schemas.leave_allowance.schemas import (
    LeaveTypeCreate, LeaveTypeSchema, LeaveAllowanceCreate,
    LeaveAllowanceSchemaS, LeaveTypeSchemaOutput, LeaveTypeUpdate, LeaveAllowanceSchema
)
from app.repository.leave_allowance.repository import LeaveTypeRepository, LeaveAllowanceRepository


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

# @router.delete("/leave_allowances/{leave_allowance_id}", response_model=LeaveAllowanceSchemaS, tags=['Leave Allowance'])
# def delete_leave_allowance(leave_allowance_id: int, db: Session = Depends(get_db)):
#     repo = LeaveAllowanceRepository(db)
#     leave_allowance = repo.delete(leave_allowance_id)
#     if not leave_allowance:
#         raise HTTPException(status_code=404, detail="LeaveAllowance not found")
#     return leave_allowance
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

