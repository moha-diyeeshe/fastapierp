from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException, status
from api.core.permissions.models import Permission, Menu
from api.core.permissions.schemas import PermissionCreateModel, PermissionUpdateModel


class PermissionService:
    async def create_permission(self, session: AsyncSession, permission_data: PermissionCreateModel) -> Permission:
        """
        Create a new permission.

        Args:
            session (AsyncSession): Database session.
            permission_data (PermissionCreateModel): Data to create a permission.

        Returns:
            Permission: The created permission.
        """
        # Check if the permission name already exists
        query = select(Permission).where(Permission.name == permission_data.name)
        result = await session.execute(query)
        existing_permission = result.scalar_one_or_none()
        if existing_permission:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Permission with name '{permission_data.name}' already exists."
            )

        # Create a new permission
        permission = Permission(**permission_data.dict())
        session.add(permission)
        await session.commit()
        await session.refresh(permission)
        return permission

    async def update_permission(self, session: AsyncSession, permission_id: int, permission_data: PermissionUpdateModel) -> Permission:
        """
        Update an existing permission.

        Args:
            session (AsyncSession): Database session.
            permission_id (int): ID of the permission to update.
            permission_data (PermissionUpdateModel): Data to update.

        Returns:
            Permission: The updated permission.
        """
        # Fetch the permission
        permission = await session.get(Permission, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with ID {permission_id} not found."
            )

        # Update permission fields
        for key, value in permission_data.dict(exclude_unset=True).items():
            setattr(permission, key, value)

        await session.commit()
        await session.refresh(permission)
        return permission

    async def delete_permission(self, session: AsyncSession, permission_id: int):
        """
        Delete a permission by its ID.

        Args:
            session (AsyncSession): Database session.
            permission_id (int): ID of the permission to delete.
        """
        # Fetch the permission
        permission = await session.get(Permission, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with ID {permission_id} not found."
            )

        # Delete the permission
        await session.delete(permission)
        await session.commit()

    async def get_permissions(self, session: AsyncSession):
        """
        Get all permissions.

        Args:
            session (AsyncSession): Database session.

        Returns:
            List[Permission]: List of permissions.
        """
        query = select(Permission)
        result = await session.execute(query)
        return result.scalars().all()

    async def get_permission_by_id(self, session: AsyncSession, permission_id: int) -> Permission:
        """
        Get a permission by its ID.

        Args:
            session (AsyncSession): Database session.
            permission_id (int): ID of the permission.

        Returns:
            Permission: The permission.
        """
        permission = await session.get(Permission, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with ID {permission_id} not found."
            )
        return permission
