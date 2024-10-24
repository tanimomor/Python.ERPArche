from sqlalchemy import Column, Integer, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

from app.models.leave_types.leave_types import LeaveType

Base = declarative_base()

class MyLeave(Base):
    __tablename__ = 'my_leaves'

    id = Column(Integer, primary_key=True)
    start_date = Column(DateTime, nullable=False)  # Required equivalent
    end_date = Column(DateTime, nullable=False)    # Required equivalent
    submit_date = Column(DateTime, nullable=False) # Required equivalent
    leave_type_id = Column(Integer, ForeignKey('leave_types.id'), nullable=False)  # Required equivalent
    leave_type = relationship(LeaveType, backref="my_leaves")
    time_off = Column(Float, default=0.0)  # Optional, default value of 0.0

    def __repr__(self):
        return (f"<MyLeave(id={self.id}, start_date={self.start_date}, "
                f"end_date={self.end_date}, submit_date={self.submit_date}, "
                f"leave_type_id={self.leave_type_id}, time_off={self.time_off})>")
