from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class LeaveYear(Base):
    __tablename__ = 'leave_years'

    id = Column(Integer, primary_key=True)
    start_date = Column(DateTime, nullable=False)  # Required equivalent
    end_date = Column(DateTime, nullable=False)    # Required equivalent

    def __repr__(self):
        return f"<LeaveYear(id={self.id}, start_date={self.start_date}, end_date={self.end_date})>"
