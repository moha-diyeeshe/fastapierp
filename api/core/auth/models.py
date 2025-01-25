from api.core.roles.models import Role, UserRoleLink
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime










# class UserBranch(SQLModel, table=True):
#     __tablename__ = "user_branch"
#     user_id: int = Field(foreign_key="user.id", primary_key=True)
#     branch_id: int = Field(foreign_key="branch.id", primary_key=True)

class User(SQLModel, table=True):
    __tablename__ = 'user'
    id: Optional[int] = Field(default=None, primary_key=True)
    active: bool = Field(default=True, alias='is_active')
    username: Optional[str] = Field(default=None, max_length=24, unique=True, index=True)
    phone: Optional[str] = Field(default=None, max_length=15)
    is_verified: bool = Field(default=False)
    email: Optional[str] = Field(default=None, max_length=255)
    password_hash: str = Field(default='', max_length=255)
    sign_in_count: int = Field(default=0)
    current_sign_in_on: Optional[datetime] = Field(default=None)
    current_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
    last_sign_in_on: Optional[datetime] = Field(default=None)
    last_sign_in_ip: Optional[str] = Field(default=None, max_length=45)
    session_token: Optional[str] = Field(default=None, max_length=100, index=True)
    user_id: Optional[str] = Field(default=None, max_length=4, unique=True, index=True)
    role_links: List["UserRoleLink"] = Relationship(back_populates="user")
    disable: bool = Field(default=False, index=True)  # Soft delete field
    # employee_id: Optional[int] = Field(default=None, foreign_key="employee.id")
    # branch_id: Optional[int] = Field(default=None, foreign_key="branch.id")
    # dept_approve_role_id: Optional[int] = Field(default=None, foreign_key="role.id")
    # division_approve_role_id: Optional[int] = Field(default=None, foreign_key="role.id")
    scm_request: bool = Field(default=False, alias='scm_request')

    @property
    def roles(self) -> List["Role"]:
        return [link.role for link in self.role_links]

    # employee: Optional["Employee"] = Relationship(back_populates="users")
    # branches: List["Branch"] = Relationship(back_populates="users", link_model=UserBranch)
    # branch: Optional["Branch"] = Relationship(back_populates="users")
    # dept_approve_role: Optional["Role"] = Relationship(back_populates="dept_approved_users")
    # division_approve_role: Optional["Role"] = Relationship(back_populates="division_approved_users")
#
# class Employee(SQLModel, table=True):
#     __tablename__ = "employee"
#     id: int = Field(default=None, primary_key=True)
#     users: List["User"] = Relationship(back_populates="employee")
#
# class Branch(SQLModel, table=True):
#     __tablename__ = "branch"
#     id: int = Field(default=None, primary_key=True)
#     users: List["User"] = Relationship(back_populates="branch")
#
# class Role(SQLModel, table=True):
#     __tablename__ = "role"
#     id: int = Field(default=None, primary_key=True)
#     dept_approved_users: List["User"] = Relationship(back_populates="dept_approve_role")
#     division_approved_users: List["User"] = Relationship(back_populates="division_approve_role")





