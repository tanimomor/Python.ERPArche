from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String)
    phone_number = Column(String, nullable=False)
    email = Column(String)
    designation = Column(String)

    def __repr__(self):
        return f"<Employee(id={self.id}, name='{self.name}')>"
