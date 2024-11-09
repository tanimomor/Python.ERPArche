# app/repositories/public_holiday_repository.py
from sqlalchemy.orm import Session
from app.models.public_holidays.public_holidays import PublicHoliday
from app.schemas.public_holidays.schemas import PublicHolidayCreate
from datetime import datetime

class PublicHolidayRepository:
    def __init__(self, db: Session):
        self.db = db

    def check_unique_date(self, date: datetime) -> bool:
        return not self.db.query(PublicHoliday).filter(PublicHoliday.date == date).first()

    def create(self, public_holiday: PublicHolidayCreate):
        holiday_date = f"{public_holiday.holiday_date} 00:00:00"
        public_holiday.holiday_date = datetime.strptime(holiday_date, "%Y-%m-%d %H:%M:%S")
        db_holiday = PublicHoliday(name=public_holiday.name, date=public_holiday.holiday_date)
        self.db.add(db_holiday)
        self.db.commit()
        self.db.refresh(db_holiday)
        return db_holiday

    def get(self, holiday_id: int):
        return self.db.query(PublicHoliday).filter(PublicHoliday.id == holiday_id).first()

    def get_all(self):
        return self.db.query(PublicHoliday).all()

    def update(self, holiday_id: int, public_holiday: PublicHolidayCreate):
        db_holiday = self.get(holiday_id)
        if db_holiday:
            db_holiday.name = public_holiday.name
            db_holiday.date = public_holiday.holiday_date
            self.db.commit()
            self.db.refresh(db_holiday)
            return db_holiday
        return None

    def delete(self, holiday_id: int):
        db_holiday = self.get(holiday_id)
        if db_holiday:
            self.db.delete(db_holiday)
            self.db.commit()
            return db_holiday
        return None
