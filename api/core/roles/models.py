# from api.core.permissions.models import RolePermissionLink
# from sqlmodel import SQLModel, Field, Relationship
# from typing import Optional, List

# class UserRoleLink(SQLModel, table=True):
#     __tablename__ = 'user_role_link'
#     user_id: Optional[int] = Field(default=None, foreign_key="user.id", primary_key=True)
#     role_id: Optional[int] = Field(default=None, foreign_key="role.id", primary_key=True)


    



# class Role(SQLModel, table=True):
#     __tablename__ = 'role'
#     id: Optional[int] = Field(default=None, primary_key=True)
#     name: str = Field(default=None, max_length=50, unique=True)
#     description: Optional[str] = Field(default=None, max_length=255)
#     # Many-to-Many Relationships
#     user_links: List["UserRoleLink"] = Relationship(back_populates="role")
#     role_links: List["RolePermissionLink"] = Relationship(back_populates="role")





from api.core.permissions.models import RolePermissionLink
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List


class Role(SQLModel, table=True):
    __tablename__ = 'role'

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(default=None, max_length=50, unique=True)
    description: Optional[str] = Field(default=None, max_length=255)
    # disabled: bool = Field(default=False, index=True)  # Soft delete indicator

    # Roles → Users (Many-to-Many via UserRoleLink)
    user_links: List["UserRoleLink"] = Relationship(back_populates="role")

    # Roles → Permissions (Many-to-Many via RolePermissionLink)
    role_links: List["RolePermissionLink"] = Relationship(back_populates="role")

    @property
    def permissions(self) -> List["Permission"]:
        return [link.permission for link in self.role_links]


class UserRoleLink(SQLModel, table=True):
    __tablename__ = 'user_role_link'

    user_id: int = Field(foreign_key="user.id", primary_key=True)
    role_id: int = Field(foreign_key="role.id", primary_key=True)

    # UserRoleLink → User (Many-to-One)
    user: "User" = Relationship(back_populates="role_links")

    # UserRoleLink → Role (Many-to-One)
    role: "Role" = Relationship(back_populates="user_links")
