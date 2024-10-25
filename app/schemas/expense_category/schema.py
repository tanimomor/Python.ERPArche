from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class ExpenseCategoryBase(BaseModel):
    category: str = Field(..., min_length=1, max_length=100)
    code: str = Field(..., min_length=1, max_length=20)
    type: str = Field(..., min_length=1, max_length=50)
    icon: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = Field(True)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "category": "Food",
                "code": "FOOD01",
                "type": "General",
                "icon": "🍔",
                "is_active": True
            }
        }
    )

class ExpenseCategoryCreate(ExpenseCategoryBase):
    pass

class ExpenseCategoryResponse(BaseModel):
    id: int
    category: str
    code: str
    type: str
    icon: Optional[str] = None
    is_active: Optional[bool] = True

    model_config = ConfigDict(from_attributes=True)
