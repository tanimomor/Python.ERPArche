from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.my_leaves.my_leaves import MyLeave
from app.schemas.my_leaves.schema import MyLeaveCreate


class MyLeaveRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_my_leave(self, leave: MyLeaveCreate) -> MyLeave:
        start_datetime, end_datetime = self._parse_dates(leave)
        self._validate_dates(start_datetime, end_datetime)
        time_off = self._calculate_time_off(start_datetime, end_datetime)
        submit_date = self._get_current_datetime()
        new_leave = self._create_leave_instance(
            start_datetime, end_datetime, submit_date, leave, time_off
        )
        return self._save_to_db(new_leave)

    def get_my_leave(self, leave_id: int) -> MyLeave:
        leave = self.db.query(MyLeave).filter(MyLeave.id == leave_id).first()
        if not leave:
            raise ValueError(f"Leave with ID {leave_id} not found.")
        return leave

    def get_all_my_leaves(self):
        return self.db.query(MyLeave).all()

    def update_my_leave(self, leave_id: int, leave_data: MyLeaveCreate) -> MyLeave:
        # Fetch the existing leave, raises ValueError if not found
        leave = self.get_my_leave(leave_id)

        # Extract existing dates from the leave object
        current_start_datetime = leave.start_date
        current_end_datetime = leave.end_date

        # Use provided dates or fall back to current dates
        start_datetime = leave_data.start_date or current_start_datetime
        end_datetime = leave_data.end_date or current_end_datetime

        # Validate the dates
        self._validate_dates(start_datetime, end_datetime)

        # Update leave details
        for key, value in leave_data.dict().items():
            setattr(leave, key, value)

        self.db.commit()
        self.db.refresh(leave)
        return leave

    def delete_my_leave(self, leave_id: int):
        leave = self.get_my_leave(leave_id)
        self.db.delete(leave)
        self.db.commit()

    def _parse_dates(self, leave: MyLeaveCreate):
        """Parse and extract start_date and end_date as datetime objects."""
        return leave.start_date, leave.end_date

    def _validate_dates(self, start_datetime: datetime, end_datetime: datetime):
        """Validate that the dates are in the future and in correct order."""
        today = datetime.now(timezone.utc).date()
        start_date, end_date = start_datetime.date(), end_datetime.date()

        if start_date <= today or end_date <= today:
            raise ValueError("Start date and end date must be in the future.")
        if start_date >= end_date:
            raise ValueError("End date must be after the start date.")

    def _calculate_time_off(self, start_datetime: datetime, end_datetime: datetime):
        """Calculate the number of days off between the start and end dates."""
        return (end_datetime.date() - start_datetime.date()).days

    def _get_current_datetime(self):
        """Get the current datetime as a timezone-aware object."""
        return datetime.now(timezone.utc)

    def _create_leave_instance(
        self, start_datetime, end_datetime, submit_date, leave, time_off
    ) -> MyLeave:
        """Create a MyLeave instance with the provided data."""
        return MyLeave(
            start_date=start_datetime,
            end_date=end_datetime,
            submit_date=submit_date,
            leave_type_id=leave.leave_type_id,
            time_off=time_off,
        )

    def _save_to_db(self, instance: MyLeave) -> MyLeave:
        """Save the given instance to the database and refresh it."""
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance