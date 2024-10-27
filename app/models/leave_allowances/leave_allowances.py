from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.async_database import Base

class LeaveAllowance(Base):
    __tablename__ = 'leave_allowances'

    id = Column(Integer, primary_key=True)
    leave_type_id = Column(Integer, ForeignKey('leave_types.id'), nullable=False)  # Establishing the many-to-one relationship
    allowance = Column(String, nullable=False)
    who = Column(String)

    leave_type = relationship("LeaveType", back_populates="leave_allowances")  # Deferred reference to LeaveType

    def __repr__(self):
        return f"<LeaveAllowance(id={self.id}, leave_type_id={self.leave_type_id}, allowance='{self.allowance}', who='{self.who}')>"
