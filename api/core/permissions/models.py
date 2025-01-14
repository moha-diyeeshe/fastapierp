# from api.core.menu.models import Menu
# from sqlmodel import SQLModel, Field, Relationship
# from typing import Optional, List




# class RolePermissionLink(SQLModel, table=True):
#     """
#     Association table for the many-to-many relationship between roles and permissions.
#     """
#     __tablename__ = 'role_permission_link'

#     role_id: int = Field(foreign_key="role.id", primary_key=True)
#     permission_id: int = Field(foreign_key="permissions.id", primary_key=True)




# class Permission(SQLModel, table=True):
#     """
#     Permission table with a foreign key to menus.
#     """
#     __tablename__ = 'permissions'

#     id: Optional[int] = Field(default=None, primary_key=True)
#     name: str = Field(max_length=100, unique=True)
#     description: Optional[str] = Field(default=None, max_length=255)
#     menu_id: Optional[int] = Field(default=None, foreign_key="menus.id")
#    # Many-to-One Relationship to Menu
#     menu: Optional["Menu"] = Relationship(back_populates="permissions")

#     # Many-to-Many Relationship to Role
#     role_links: List["RolePermissionLink"] = Relationship(back_populates="permission")
   



from api.core.menu.models import Menu
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List


class Permission(SQLModel, table=True):
    __tablename__ = 'permissions'

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    description: Optional[str] = Field(default=None, max_length=255)
    menu_id: Optional[int] = Field(default=None, foreign_key="menus.id")
    # disabled: bool = Field(default=False, index=True)  # Soft delete indicator

    # Permissions → Menus (Many-to-One)
    menu: Optional[Menu] = Relationship(back_populates="permissions")

    # Permissions → Roles (Many-to-Many via RolePermissionLink)
    role_links: List["RolePermissionLink"] = Relationship(back_populates="permission")



    @property
    def roles(self) -> List["Role"]:
        return [link.role for link in self.role_links]


class RolePermissionLink(SQLModel, table=True):
    __tablename__ = 'role_permission_link'

    role_id: int = Field(foreign_key="role.id", primary_key=True)
    permission_id: int = Field(foreign_key="permissions.id", primary_key=True)

    # RolePermissionLink → Role (Many-to-One)
    role: "Role" = Relationship(back_populates="role_links")

    # RolePermissionLink → Permission (Many-to-One)
    permission: "Permission" = Relationship(back_populates="role_links")
