from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base
from sqlalchemy.orm import relationship


class Employee(Base):
    __tablename__ = 'employees'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String)
    phone_number = Column(String, nullable=False)
    email = Column(String)
    designation = Column(String)

    #Relationshiop
    sales_returns = relationship('SalesReturn', back_populates='employee')

    def __repr__(self):
        return f"<Employee(id={self.id}, name='{self.name}')>"
