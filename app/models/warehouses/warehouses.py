from sqlalchemy import Column, Integer, String
from app.database.async_database import Base

class Warehouse(Base):
    __tablename__ = 'warehouses'

    id = Column(Integer, primary_key=True)  # Primary key
    name = Column(String, nullable=False)  # Required name
    address = Column(String, nullable=False)  # Required address
    description = Column(String, nullable=True)  # Optional description

    def __repr__(self):
        return f"<Warehouse(id={self.id}, name='{self.name}', address='{self.address}')>"
