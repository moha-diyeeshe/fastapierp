import logging
from api.core.auth.models import User
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException, status
from typing import List, Optional, Dict, Any
from .schemas import RoleCreateModel, RoleUpdateModel
from .models import Role


class RoleService:
    async def get_role_by_name(self, session: AsyncSession, name: str) -> Optional[Role]:
        """
        Retrieve a role by its name.

        Args:
            session (AsyncSession): Database session.
            name (str): The name of the role.

        Returns:
            Role: The role object if found, else None.
        """
        query = select(Role).where(Role.name == name)
        result = await session.exec(query)
        return result.first()

    async def create_role(self, session: AsyncSession, role_data: RoleCreateModel) -> Role:
        """
        Create a new role.

        Args:
            session (AsyncSession): Database session.
            role_data (RoleCreateModel): Data for creating a new role.

        Raises:
            HTTPException: If a role with the same name already exists.

        Returns:
            Role: The newly created role object.
        """
        existing_role = await self.get_role_by_name(session, role_data.name)
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role with this name already exists"
            )
        role = Role(**role_data.model_dump())
        session.add(role)
        await session.commit()
        await session.refresh(role)
        return role




    async def get_all_roles(
        self, session: AsyncSession, query: Optional[str] = None, limit: int = 10, offset: int = 0
    ) -> Dict[str, Any]:
        """
        Retrieve all roles with optional filtering and pagination.

        Args:
            session (AsyncSession): Database session.
            query (Optional[str]): Search query to filter roles by name.
            limit (int): The maximum number of roles to return. Use -1 for no limit. Default is 10.
            offset (int): The number of roles to skip before starting to collect the result set.

        Returns:
            dict: A dictionary containing the roles and pagination details.
        """
        # Base query
        statement = select(Role)

        # Apply search query if provided
        if query:
            statement = statement.where(Role.name.ilike(f"%{query}%"))

        # Get total count before pagination
        total_result = await session.exec(statement)
        total_roles = total_result.all()
        total = len(total_roles)

        # Apply pagination only if limit is not -1
        if limit != -1:
            roles = total_roles[offset: offset + limit]
        else:
            roles = total_roles

        # Return roles with pagination metadata
        return {
            "roles": roles,
            "total": total,
            "limit": limit,
            "offset": offset,
            "query": query,
        }



    async def get_role_by_id(self, session: AsyncSession, role_id: int) -> Role:
        """
        Retrieve a role by its ID.

        Args:
            session (AsyncSession): Database session.
            role_id (int): The ID of the role.

        Raises:
            HTTPException: If the role with the given ID does not exist.

        Returns:
            Role: The role object if found.
        """
        role = await session.get(Role, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        return role

    async def update_role(
        self, session: AsyncSession, role_id: int, role_data: RoleUpdateModel
    ) -> Role:
        """
        Update a role by its ID.

        Args:
            session (AsyncSession): Database session.
            role_id (int): The ID of the role to update.
            role_data (RoleUpdateModel): Data to update the role.

        Raises:
            HTTPException: If the role with the given ID does not exist.

        Returns:
            Role: The updated role object.
        """
        role = await self.get_role_by_id(session, role_id)
        for field, value in role_data.model_dump(exclude_unset=True).items():
            setattr(role, field, value)
        await session.commit()
        await session.refresh(role)
        return role

    async def delete_role(self, session: AsyncSession, role_id: int) -> Dict[str, str]:
        """
        Delete a role by its ID.

        Args:
            session (AsyncSession): Database session.
            role_id (int): The ID of the role to delete.

        Raises:
            HTTPException: If the role with the given ID does not exist.

        Returns:
            dict: A confirmation message.
        """
        role = await self.get_role_by_id(session, role_id)
        await session.delete(role)
        await session.commit()
        return {"message": f"Role with ID {role_id} has been deleted."}
    









    