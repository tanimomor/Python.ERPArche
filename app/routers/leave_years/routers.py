from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Annotated
from app.schemas.leave_years.schemas import LeaveYearCreate, LeaveYearResponse
from ...repositories.leave_years.repository import LeaveYearRepository
from ...database.database import get_db
from ...repositories.my_leaves.repository import MyLeaveRepository
from ...schemas.my_leaves.schema import MyLeaveResponse, MyLeaveCreate

router = APIRouter()

def get_my_leave_repository(db: Session = Depends(get_db)):
    return MyLeaveRepository(db)

@router.post("/my_leaves/", response_model=MyLeaveResponse, tags=["My Leaves"])
async def create_my_leave(leave: MyLeaveCreate, leave_repo: MyLeaveRepository = Depends(get_my_leave_repository)):
    db_leave = leave_repo.create_my_leave(leave)
    return db_leave

@router.get("/my_leaves/{leave_id}", response_model=MyLeaveResponse, tags=["My Leaves"])
async def get_my_leave(leave_id: int, leave_repo: MyLeaveRepository = Depends(get_my_leave_repository)):
    db_leave = leave_repo.get_my_leave(leave_id)
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave request not found.")
    return db_leave

@router.get("/my_leaves/", response_model=List[MyLeaveResponse], tags=["My Leaves"])
async def get_all_my_leaves(leave_repo: MyLeaveRepository = Depends(get_my_leave_repository)):
    return leave_repo.get_all_my_leaves()

@router.put("/my_leaves/{leave_id}", response_model=MyLeaveResponse, tags=["My Leaves"])
async def update_my_leave(leave_id: int, leave: MyLeaveCreate, leave_repo: MyLeaveRepository = Depends(get_my_leave_repository)):
    db_leave = leave_repo.update_my_leave(leave_id, leave)
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave request not found.")
    return db_leave

@router.delete("/my_leaves/{leave_id}", tags=["My Leaves"])
async def delete_my_leave(leave_id: int, leave_repo: MyLeaveRepository = Depends(get_my_leave_repository)):
    success = leave_repo.delete_my_leave(leave_id)
    if not success:
        raise HTTPException(status_code=404, detail="Leave request not found.")
    return {"message": "Leave request deleted successfully"}