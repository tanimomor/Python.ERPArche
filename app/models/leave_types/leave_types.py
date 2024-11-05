from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class LeaveType(Base):
    __tablename__ = "leave_types"  # Name of the database table

    id = Column(Integer, primary_key=True, index=True)  # Primary key for LeaveType
    name = Column(String, unique=True, index=True)  # Unique name for the leave type
    description = Column(String, nullable=True)  # Optional description field

    # One-to-Many relationship with LeaveAllowance
    allowances = relationship("LeaveAllowance", back_populates="leave_type")
