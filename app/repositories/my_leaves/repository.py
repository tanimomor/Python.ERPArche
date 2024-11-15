from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.my_leaves.my_leaves import MyLeave
from app.schemas.my_leaves.schema import MyLeaveCreate

class MyLeaveRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_my_leave(self, leave: MyLeaveCreate) -> MyLeave:
        # Parse start_date and end_date as datetime objects
        start_date = leave.start_date
        end_date = leave.end_date

        # Get today's date as a datetime object at midnight
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        # Check that start_date and end_date are not in the past
        if start_date < today or end_date < today:
            raise ValueError("Start date and end date cannot be in the past.")

        # Calculate the time_off (difference between start_date and end_date)
        time_off = (end_date - start_date).days if start_date and end_date else 0.0

        # Set the submit_date to the current datetime
        submit_date = datetime.now()

        # Create the new MyLeave instance
        new_leave = MyLeave(
            start_date=start_date,
            end_date=end_date,
            submit_date=submit_date,
            leave_type_id=leave.leave_type_id,
            time_off=time_off,
        )

        # Add the new leave to the database
        self.db.add(new_leave)
        self.db.commit()
        self.db.refresh(new_leave)
        return new_leave

    def get_my_leave(self, leave_id: int):
        return self.db.query(MyLeave).filter(MyLeave.id == leave_id).first()

    def get_all_my_leaves(self):
        return self.db.query(MyLeave).all()

    def update_my_leave(self, leave_id: int, leave_data: MyLeaveCreate) -> MyLeave:
        leave = self.get_my_leave(leave_id)
        if leave:
            for key, value in leave_data.dict().items():
                setattr(leave, key, value)
            self.db.commit()
            self.db.refresh(leave)
        return leave

    def delete_my_leave(self, leave_id: int) -> bool:
        leave = self.get_my_leave(leave_id)
        if leave:
            self.db.delete(leave)
            self.db.commit()
            return True
        return False
