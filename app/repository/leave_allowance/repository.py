from http.client import HTTPException
from fastapi import HTTPException
from app.schemas.leave_allowance.schemas import LeaveTypeCreate, LeaveTypeUpdate, LeaveAllowanceSchema
from sqlalchemy.orm import Session, joinedload
from app.models.leave_allowance.models import LeaveAllowance, LeaveType
from app.schemas.leave_allowance.schemas import LeaveAllowanceCreate


class LeaveTypeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, leave_type_data: LeaveTypeCreate):
        leave_type = LeaveType(**leave_type_data.dict())
        self.db.add(leave_type)
        self.db.commit()
        self.db.refresh(leave_type)
        return leave_type

    def get(self, leave_type_id: int):
        return self.db.query(LeaveType).filter(LeaveType.id == leave_type_id).first()
    def get_by_id(self, id: int):
        # Fetch a single leave type by id
        leave_type = self.db.query(LeaveType).filter(LeaveType.id == id).first()
        if leave_type:
            return {
                "id": leave_type.id,
                "name": leave_type.name,  # Adjust this based on your schema
                # Add any other fields you need to return
            }
        return None  # Return None if not found

    def get_all(self, skip: int = 0, limit: int = 10):
        # Fetch multiple leave types with pagination
        leave_types = self.db.query(LeaveType).offset(skip).limit(limit).all()

        # Construct the response list with the desired structure for multiple records
        response = [
            {
                "id": leave_type.id,
                "name": leave_type.name,  # Adjust this based on your schema
                # Add any other fields you need to return
            }
            for leave_type in leave_types
        ]

        return response

    # def get_all(self, skip: int, limit: int):
    #     return self.db.query(LeaveType).offset(skip).limit(limit).all()

    def update(self, leave_type_id: int, leave_type_update: LeaveTypeUpdate):
        leave_type = self.get(leave_type_id)
        if leave_type:
            if leave_type_update.name is not None:
                leave_type.name = leave_type_update.name
            if leave_type_update.description is not None:
                leave_type.description = leave_type_update.description
            self.db.commit()
            self.db.refresh(leave_type)
        return leave_type

    def is_used_as_foreign_key(self, leave_type_id: int) -> bool:
        # Check if the leave type is used in LeaveAllowance
        return self.db.query(LeaveAllowance).filter(LeaveAllowance.leave_type_id == leave_type_id).count() > 0

    def delete(self, leave_type_id: int):
        leave_type = self.get(leave_type_id)
        if leave_type:
            self.db.delete(leave_type)
            self.db.commit()
            return leave_type
        else:
            raise HTTPException(status_code=404, detail="LeaveType not found")


class LeaveAllowanceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, leave_allowance_data: LeaveAllowanceCreate):
        leave_allowance = LeaveAllowance(**leave_allowance_data.dict())
        self.db.add(leave_allowance)
        self.db.commit()
        self.db.refresh(leave_allowance)
        return leave_allowance

    def get_by_id(self, id: int):
        # Fetch a single leave allowance by id
        allowance = (
            self.db.query(LeaveAllowance)
            .options(joinedload(LeaveAllowance.leave_type))
            .filter(LeaveAllowance.id == id)
            .first()
        )
        if allowance:
            # Return a dictionary matching the desired structure for an individual record
            return {
                "leave_type_name": allowance.leave_type.name,
                "allowance": allowance.allowance,
                "who": allowance.who,
                "id": allowance.id
            }
        return None  # Return None if not found

    def get_all(self, skip: int = 0, limit: int = 10):
        # Fetch multiple leave allowances with pagination
        allowances = (
            self.db.query(LeaveAllowance)
            .options(joinedload(LeaveAllowance.leave_type))
            .offset(skip)
            .limit(limit)
            .all()
        )

        # Construct the response list with the desired structure for multiple records
        response = [
            {
                "leave_type_name": allowance.leave_type.name,
                "allowance": allowance.allowance,
                "who": allowance.who,
                "id": allowance.id
            }
            for allowance in allowances
        ]

        return response

    # def delete(self, leave_allowance_id: int):
    #     leave_allowance = self.db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
    #     if leave_allowance:
    #         self.db.delete(leave_allowance)
    #         self.db.commit()
    #     return leave_allowance

    def get_leave_allowance(self, leave_allowance_id: int) -> LeaveAllowance:
        leave_allowance = self.db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
        if not leave_allowance:
            raise HTTPException(status_code=404, detail="LeaveAllowance not found")
        return leave_allowance

    def get_leave_type(self, leave_type_id: int) -> LeaveType:
        leave_type = self.db.query(LeaveType).filter(LeaveType.id == leave_type_id).first()
        if not leave_type:
            raise HTTPException(status_code=404, detail="LeaveType not found")
        return leave_type

    def delete_leave_allowance(self, leave_allowance: LeaveAllowance):
        self.db.delete(leave_allowance)
        self.db.commit()



    def update(self, leave_allowance_id: int, leave_allowance_update: LeaveAllowanceCreate):
        leave_allowance = self.db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()
        if leave_allowance:
            if leave_allowance_update.leave_type_id is not None:
                leave_allowance.leave_type_id = leave_allowance_update.leave_type_id
            if leave_allowance_update.allowance is not None:
                leave_allowance.allowance = leave_allowance_update.allowance
            if leave_allowance_update.who is not None:
                leave_allowance.who = leave_allowance_update.who
            self.db.commit()
            self.db.refresh(leave_allowance)
        return leave_allowance

    def get(self, leave_allowance_id: int):
        # Retrieve a leave allowance by ID
        return self.db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()

    def get(self, leave_allowance_id: int):
        return self.db.query(LeaveAllowance).filter(LeaveAllowance.id == leave_allowance_id).first()

