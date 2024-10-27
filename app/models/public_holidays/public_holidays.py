from sqlalchemy import Column, Integer, String, DateTime
from app.database.async_database import Base

class PublicHoliday(Base):
    __tablename__ = 'public_holidays'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)  # Making name required
    date = Column(DateTime, nullable=False)  # Making date required

    def __repr__(self):
        return f"<PublicHoliday(id={self.id}, name='{self.name}', date='{self.date}')>"
