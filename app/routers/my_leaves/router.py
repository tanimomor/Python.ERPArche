from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.database import get_db
from app.repositories.my_leaves.repository import MyLeaveRepository
from app.schemas.my_leaves.schema import MyLeaveCreate, MyLeaveResponse

my_leave_router = APIRouter()

@my_leave_router.post("/", response_model=MyLeaveCreate)
def create_my_leave(leave: MyLeaveCreate, db: Session = Depends(get_db)):
    repo = MyLeaveRepository(db)
    return repo.create_my_leave(leave)

@my_leave_router.get("/{leave_id}", response_model=MyLeaveResponse)
def get_my_leave(leave_id: int, db: Session = Depends(get_db)):
    repo = MyLeaveRepository(db)
    leave = repo.get_my_leave(leave_id)
    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    return leave

@my_leave_router.get("/", response_model=List[MyLeaveResponse])
def list_my_leaves(db: Session = Depends(get_db)):
    repo = MyLeaveRepository(db)
    return repo.get_all_my_leaves()

@my_leave_router.put("/{leave_id}", response_model=MyLeaveResponse)
def update_my_leave(leave_id: int, leave: MyLeaveCreate, db: Session = Depends(get_db)):
    repo = MyLeaveRepository(db)
    updated_leave = repo.update_my_leave(leave_id, leave)
    if not updated_leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    return updated_leave

@my_leave_router.delete("/{leave_id}")
def delete_my_leave(leave_id: int, db: Session = Depends(get_db)):
    repo = MyLeaveRepository(db)
    leave = repo.delete_my_leave(leave_id)
    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    return {"detail": "Leave deleted"}
