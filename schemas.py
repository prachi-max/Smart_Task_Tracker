from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# used when passing data in code (not required for template forms but useful)
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None

class TaskOut(TaskCreate):
    id: int
    is_completed: bool
    created_at: datetime
    owner_id: int

    class Config:
        orm_mode = True
