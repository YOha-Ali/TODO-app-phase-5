from sqlmodel import SQLModel, Field
from typing import Optional

from sqlmodel import SQLModel, Field
from typing import Optional

class TaskBase(SQLModel):
    title: str = Field(index=True)
    is_complete: bool = Field(default=False)

class TaskCreate(TaskBase):
    pass

class TaskUpdate(SQLModel):
    title: Optional[str] = None
    is_complete: Optional[bool] = None

class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(default=1)

class TaskPublic(TaskBase):
    id: int
    user_id: int