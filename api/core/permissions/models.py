from api.core.menu.models import Menu
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List




class RolePermissionLink(SQLModel, table=True):
    """
    Association table for the many-to-many relationship between roles and permissions.
    """
    __tablename__ = 'role_permission_link'

    role_id: int = Field(foreign_key="role.id", primary_key=True)
    permission_id: int = Field(foreign_key="permissions.id", primary_key=True)


class Permission(SQLModel, table=True):
    """
    Permission table with a foreign key to menus.
    """
    __tablename__ = 'permissions'

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    description: Optional[str] = Field(default=None, max_length=255)
    menu_id: Optional[int] = Field(default=None, foreign_key="menus.id")

    # Relationship with Menu
    menu: Optional[Menu] = Relationship()

    # Permissions can be assigned to roles (many-to-many relationship)
