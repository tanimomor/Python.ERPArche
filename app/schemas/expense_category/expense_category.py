from pydantic import BaseModel, Field


class ExpenseCategoryBase(BaseModel):
    category: str = Field(..., min_length=1)  # Required, cannot be empty
    code: str = Field(..., min_length=1)  # Required, cannot be empty
    type: str = Field(..., min_length=1)  # Required, cannot be empty
    icon: str | None = None  # Optional

    class Config:
        orm_mode = True  # To enable ORM support for models from SQLAlchemy, etc.
