from pydantic import BaseModel, Field
from typing import Optional

class ExpenseCategoryBase(BaseModel):
    category: str = Field(..., min_length=1, max_length=100)  # Required category with length constraints
    code: str = Field(..., min_length=1, max_length=20)      # Required code with length constraints
    type: str = Field(..., min_length=1, max_length=50)      # Required type with length constraints
    icon: Optional[str] = Field(None, max_length=50)          # Optional icon with a max length constraint
    is_active: Optional[bool] = Field(True)                    # Boolean flag for active status

    class Config:
        orm_mode = True  # This allows Pydantic to work with SQLAlchemy models
        json_schema_extra = {
            "example": {
                "category": "Food",
                "code": "FOOD01",
                "type": "General",
                "icon": "🍔",
                "is_active": True
            }
        }

class ExpenseCategoryCreate(ExpenseCategoryBase):
    pass

class ExpenseCategoryResponse(ExpenseCategoryBase):
    pass