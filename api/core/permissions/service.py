import logging
from typing import Any, Dict, List, Optional
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import joinedload
from fastapi import HTTPException, status
from api.core.permissions.models import Permission
from api.core.menu.models import Menu
from sqlalchemy.orm import selectinload



class PermissionService:
    """
    Service class handling database queries and reusable functions for permissions.
    """

    async def create_permission_query(self, session: AsyncSession, permission_data: dict) -> Permission:
        """
        Query to create a new permission.
        """
        permission = Permission(**permission_data)
        session.add(permission)
        await session.commit()
        await session.refresh(permission)
        return permission

    async def check_permission_exists(self, session: AsyncSession, name: str) -> Optional[Permission]:
        """
        Check if a permission with the given name exists.
        """
        query = select(Permission).where(Permission.name == name)
        result = await session.exec(query)
        return result.first()
    


    async def check_menu_exists(self, session: AsyncSession, menu_id: int) -> bool:
        """
        Check if a menu with the given ID exists.

        Args:
            session (AsyncSession): Database session.
            menu_id (int): ID of the menu to check.

        Returns:
            bool: True if the menu exists, False otherwise.
        """
        query = select(Menu).where(Menu.id == menu_id, Menu.disable == False)
        result = await session.exec(query)
        return result.first() is not None









    async def update_permission_query(self, session: AsyncSession, permission: Permission, update_data: dict) -> Permission:
        """
        Query to update a permission object.
        """
        for key, value in update_data.items():
            setattr(permission, key, value)
        await session.commit()
        await session.refresh(permission)
        return permission

    async def delete_permission_query(self, session: AsyncSession, permission: Permission):
        """
        Soft-delete a permission by setting its `disable` field to True.
        """
        permission.disable = True  # Set disable to True to mark it as deleted
        await session.commit()     # Commit the change
        await session.refresh(permission)  # Refresh the instance to reflect changes
        return permission


    async def get_all_permissions_query(self, session: AsyncSession, query: Optional[str] = None):
        """
        Fetch all active (non-disabled) permissions with their associated menus, with optional filtering.
        """
        stmt = (
            select(Permission)
            .where(Permission.disable == False)  # Exclude disabled permissions
            .options(selectinload(Permission.menu))  # Eagerly load the menu relationship
        )

        if query:
            stmt = stmt.where(Permission.name.ilike(f"%{query}%"))

        result = await session.exec(stmt)
        return result.all()  # Return all active permissions


    
    
    
    async def get_permission_by_id_query(self, session: AsyncSession, permission_id: int):
        """
        Query to fetch an active (non-disabled) permission by its ID, including the menu relationship.
        """
        stmt = (
            select(Permission)
            .where(Permission.id == permission_id, Permission.disable == False)  # Exclude disabled permissions
            .options(selectinload(Permission.menu))  # Eagerly load the menu relationship
        )
        result = await session.exec(stmt)
        permission = result.first()

        return permission

