from sqlalchemy import Column, Integer, String, Boolean
from app.database.async_database import Base

class ExpenseCategory(Base):
    __tablename__ = 'expense_categories'

    id = Column(Integer, primary_key=True, autoincrement=True)  # Primary Key
    category = Column(String, nullable=False)  # Required category
    code = Column(String, nullable=False, unique=True)  # Required code
    type = Column(String, nullable=False)  # Required type
    icon = Column(String, nullable=True)  # Optional icon
    is_active = Column(Boolean, default=True)  # Boolean flag for active status

    def __repr__(self):
        return f"<ExpenseCategory(id={self.id}, category='{self.category}', code='{self.code}', type='{self.type}', is_active={self.is_active})>"
