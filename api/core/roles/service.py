from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.sql import delete
from typing import List, Optional, Tuple
from api.core.permissions.models import Permission, RolePermissionLink
from .models import Role
from sqlalchemy.orm import selectinload


class RoleService:
    async def get_role_by_id(self, session: AsyncSession, role_id: int) -> Optional[Role]:
        """
        Fetch an active (non-disabled) role by its ID.
        """
        stmt = select(Role).where(Role.id == role_id, Role.disable == False)  # Exclude disabled roles
        result = await session.exec(stmt)
        role = result.first()

        return role

    async def get_role_by_name(self, session: AsyncSession, name: str) -> Optional[Role]:
        """
        Fetch a role by its name.
        """
        statement = select(Role).where(Role.name == name)
        result = await session.exec(statement)
        return result.first()




    async def get_all_roles(self, session: AsyncSession, query: Optional[str] = None) -> List[Role]:
        """
        Fetch all roles, including permissions and menus, optionally filtered by a query string.
        """
        stmt = (
            select(Role)
            .where(Role.disable == False)
            .options(
                selectinload(Role.role_links).selectinload(RolePermissionLink.permission).selectinload(Permission.menu)
            )
        )

        if query:
            stmt = stmt.where(Role.name.ilike(f"%{query}%"))

        result = await session.exec(stmt)
        return result.all()

    async def get_role_with_relationships(self, session: AsyncSession, role_id: int) -> Optional[Role]:
        """
        Fetch a single role by its ID, including permissions and menus, using selectinload.
        """
        stmt = (
            select(Role)
            .where(Role.id == role_id,Role.disable == False)
            .options(
                selectinload(Role.role_links)  # Eager load RolePermissionLink
                .selectinload(RolePermissionLink.permission)  # Eager load Permission
                .selectinload(Permission.menu),  # Eager load Menu
            )
        )
        result = await session.exec(stmt)
        return result.first()

    async def create_role(self, session: AsyncSession, role_data: Role) -> Role:
        """
        Insert a new role into the database and return it.
        """
        session.add(role_data)
        await session.commit()
        await session.refresh(role_data)  # Refresh to get the assigned ID
        return role_data

    async def update_role(self, session: AsyncSession, role: Role) -> Role:
        """
        Commit updates to a role object.
        """
        await session.commit()
        await session.refresh(role)
        return role

    async def delete_role(self, session: AsyncSession, role: Role) -> None:
        """
        Delete a role from the database in soft.
        """
        role.disable = True  # Mark the role as disabled
        await session.commit()  # Commit the changes to the database
        await session.refresh(role)  # Refresh the role instance to reflect the latest state
        return role


   

    async def delete_existing_permissions(self, session: AsyncSession, role_id: int) -> None:
        """
        Remove all permissions for a specific role.
        """
        await session.exec(
            delete(RolePermissionLink).where(RolePermissionLink.role_id == role_id)
        )
        await session.commit()




    async def get_existing_permissions(
            self, session: AsyncSession, role_id: int
    ) -> List[Permission]:
        """
        Fetch all existing permissions for a given role.

        Args:
            session (AsyncSession): Database session.
            role_id (int): ID of the role to fetch permissions for.

        Returns:
            List[Permission]: A list of existing permissions for the role.
        """
        existing_links = await session.exec(
            select(RolePermissionLink).where(RolePermissionLink.role_id == role_id)
        )
        existing_links = existing_links.all()

        existing_permissions = []
        for link in existing_links:
            permission = await session.get(Permission, link.permission_id)
            if permission:
                existing_permissions.append(permission)
        return existing_permissions






    async def add_permissions_to_role(
            self, session: AsyncSession, role_id: int, permission_ids: List[int]
    ) -> None:
        """
        Assign new permissions to a role.
        """
        for permission_id in permission_ids:
            session.add(RolePermissionLink(role_id=role_id, permission_id=permission_id))
        await session.commit()






    async def get_role_permissions_difference(
    self, session: AsyncSession, role_id: int
) -> Tuple[List[Permission], List[Permission]]:
        """
        Fetch the permissions a role currently has and those it does not.

        Args:
            session (AsyncSession): Database session.
            role_id (int): ID of the role to fetch permissions for.

        Returns:
            Tuple[List[Permission], List[Permission]]: Two lists:
                                                    - Assigned permissions
                                                    - All permissions (to calculate unassigned permissions externally)
        """
        # Fetch all active permissions
        all_permissions_query = select(Permission).where(Permission.disable == False)
        all_permissions_result = await session.exec(all_permissions_query)
        all_permissions = all_permissions_result.all()

        # Fetch permissions assigned to the role
        assigned_permissions_query = (
            select(Permission)
            .join(RolePermissionLink, RolePermissionLink.permission_id == Permission.id)
            .where(RolePermissionLink.role_id == role_id, Permission.disable == False)
        )
        assigned_permissions_result = await session.exec(assigned_permissions_query)
        assigned_permissions = assigned_permissions_result.all()

        # Return both lists for external processing
        return assigned_permissions, all_permissions
