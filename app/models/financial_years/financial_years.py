from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class FinancialYear(Base):
    __tablename__ = 'financial_years'

    id = Column(Integer, primary_key=True)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)

    def __repr__(self):
        return f"<FinancialYear(id={self.id}, start_date='{self.start_date}', end_date='{self.end_date}')>"
