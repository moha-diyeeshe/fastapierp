from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List

class UserRoleLink(SQLModel, table=True):
    __tablename__ = 'user_role_link'
    user_id: Optional[int] = Field(default=None, foreign_key="user.id", primary_key=True)
    role_id: Optional[int] = Field(default=None, foreign_key="role.id", primary_key=True)



class Role(SQLModel, table=True):
    __tablename__ = 'role'
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(default=None, max_length=50, unique=True)
    description: Optional[str] = Field(default=None, max_length=255)

