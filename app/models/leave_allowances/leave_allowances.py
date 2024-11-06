from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base





class LeaveAllowance(Base):
    __tablename__ = "leave_allowances"  # Name of the database table

    id = Column(Integer, primary_key=True, index=True)  # Primary key for LeaveAllowance
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"))  # Foreign key to LeaveType
    allowance = Column(String)  # Allowance as a String field
    who = Column(String, nullable=True)  # Optional field for who can use this leave

    # Relationship to LeaveType
    leave_type = relationship("LeaveType", back_populates="allowances")
