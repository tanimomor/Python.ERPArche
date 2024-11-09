from sqlalchemy import Column, Integer, String
from app.database.database import Base

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    account_name = Column(String, nullable=True)
    address = Column(String, nullable=True)
    phone_number = Column(String, nullable=False)
    email = Column(String, nullable=True)

    def __repr__(self):
        return f"<Supplier(id={self.id}, name='{self.name}', phone_number='{self.phone_number}')>"
