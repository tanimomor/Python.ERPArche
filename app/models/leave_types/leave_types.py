from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.models.leave_allowances.leave_allowances import LeaveAllowance

Base = declarative_base()

class LeaveType(Base):
    __tablename__ = 'leave_types'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)

    # Establishing a relationship with LeaveAllowance
    leave_allowances = relationship(LeaveAllowance, back_populates="leave_type")

    def __repr__(self):
        return f"<LeaveType(id={self.id}, name='{self.name}', description='{self.description}')>"