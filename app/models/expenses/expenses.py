# leave_allowances.py
from sqlalchemy import Column, Integer, String, Date, Float
from app.database.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    expense_date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    file_path = Column(String, nullable=True)  # Path to the uploaded file (receipt)
    proof_of_explanation = Column(String, nullable=False)
    notes = Column(String, nullable=True)
    job_reference = Column(String, nullable=True)
    category = Column(String, nullable=False)
