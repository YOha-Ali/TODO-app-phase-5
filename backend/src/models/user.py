from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)

class UserCreate(UserBase):
    password: str

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str

    # tasks: List["Task"] = Relationship(back_populates="owner") # Temporarily removed

class UserPublic(UserBase):
    id: int

class UserInDB(User):
    pass
