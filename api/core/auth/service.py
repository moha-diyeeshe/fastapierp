from typing import List, Optional, Tuple
from api.core.permissions.models import Permission, RolePermissionLink
from api.core.roles.models import Role, UserRoleLink
from api.utility.errors import BecoException
from sqlmodel import select, or_, and_,func
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.auth.models import User
from api.utility.totp import TOTPService
from .schemas import UserCreateModel, UserTotpModel
from api.utility.utils import generate_hashed_password
from fastapi import HTTPException, status
from api.core.roles.service import RoleService
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import delete


class UserService:
    async def get_user_by_phone(
            self,
            session: AsyncSession,
            username: Optional[str] = None,
            phone: Optional[str] = None,
            email: Optional[str] = None
    ):

        # Build the query conditionally based on the provided arguments
        filters = [User.disable == False]  # Ensure the user is not disabled
        if phone:
            filters.append(User.phone == phone)
        if username:
            filters.append(User.username == username)
        if email:
            filters.append(User.email == email)
        # Combine filters using `or_`
        statement = select(User).where(and_(*filters))

        result = await session.exec(statement)

        user = result.first()

        return user

    async def get_user_by_id(self, session: AsyncSession, user_id: int) -> Optional[User]:
        """
        Retrieve a user by their ID, excluding disabled users.
        """
        statement = select(User).where(User.id == user_id, User.disable == False)
        result = await session.exec(statement)
        return result.first()



    async def user_exists(
            self,
            session: AsyncSession,
            username: Optional[str] = None,
            phone: Optional[str] = None,
            email: Optional[str] = None
    ):
        user = await self.get_user_by_phone(session=session, username=username, phone=phone, email=email)
        return True if user is not None else False

    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        user_data_dict = user_data.model_dump()

        new_user = User(**user_data_dict)

        new_user.password_hash = generate_hashed_password(
            user_data_dict["password"])
        new_user.session_token = TOTPService.generate_user_secret()

        session.add(new_user)

        await session.commit()

        return new_user

    async def update_user(self, user: User, user_data: dict, session: AsyncSession):
        for k, v in user_data.items():
            setattr(user, k, v)

        await session.commit()

        return user

    async def update_user_session_token(self, user_id: int, secret: str, session: AsyncSession):
        # Query the user asynchronously
        result = await session.exec(select(User).filter(User.id == user_id, User.disable == False))
        user = result.first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.session_token = secret

        # Commit the transaction
        await session.commit()

        # Refresh the instance to reflect changes
        await session.refresh(user)

        return user

    async def get_all_users(self, session: AsyncSession):
        result = await session.exec(select(User))
        users = result.all()
        return users

    async def update_user_session_token(self, user_id: int, secret: str, session: AsyncSession):
        # Query the user asynchronously
        result = await session.exec(select(User).filter(User.id == user_id, User.disable == False))
        user = result.first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.session_token = secret

        # Commit the transaction
        await session.commit()
        # Refresh the instance to reflect changes
        await session.refresh(user)
        return user

    async def get_existing_user_roles(
    self, session: AsyncSession, user_id: int, role_ids: Optional[List[int]] = None
) -> List[Role]:
        """
        Fetch all existing roles assigned to a user. Optionally filter by specific role IDs.

        Args:
            session (AsyncSession): Database session.
            user_id (int): ID of the user to fetch roles for.
            role_ids (Optional[List[int]]): Optional list of role IDs to filter by.

        Returns:
            List[Role]: A list of roles assigned to the user.
        """
        query = select(UserRoleLink).where(UserRoleLink.user_id == user_id)
        if role_ids:
            query = query.where(UserRoleLink.role_id.in_(role_ids))

        user_role_links = await session.exec(query)
        user_role_links = user_role_links.all()

        roles = []
        for link in user_role_links:
            role = await session.get(Role, link.role_id)
            if role:
                roles.append(role)

        return roles










    async def delete_user_roles(self, session: AsyncSession, user_id: int) -> None:
        """
        Delete all roles assigned to a user.
        """
        await session.exec(
            delete(UserRoleLink).where(UserRoleLink.user_id == user_id)
        )
        await session.commit()






    async def assign_roles(self, session: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        """
        Assign new roles to a user.
        """
        for role_id in role_ids:
            session.add(UserRoleLink(user_id=user_id, role_id=role_id))
        await session.commit()









    async def get_all_users_with_hierarchy(
    self,
    session: AsyncSession,
    query: Optional[str] = None,  # Search term for email or phone
    limit: int = 10,              # Number of records to return
    offset: int = 0               # Number of records to skip
) -> Tuple[List[User], int]:
        """
        Fetch all users with their roles, permissions, and menus, including pagination and search.

        Args:
            session (AsyncSession): Database session.
            query (Optional[str]): Optional search term to filter by email or phone.
            limit (int): Number of records to return. Use -1 for no limit.
            offset (int): Number of records to skip (for pagination).

        Returns:
            Tuple[List[User], int]: List of users with their hierarchy and total count.
        """
        # Build the base query
        stmt = select(User)

        # Apply search filter if query is provided
        if query:
            stmt = stmt.where(
                or_(
                    User.email.ilike(f"%{query}%"),  # Filter by email
                    User.phone.ilike(f"%{query}%"),  # Filter by phone
                )
            )

        # Get the total count of users
        total_count_result = await session.exec(stmt.with_only_columns(func.count()))
        total_count = total_count_result.first()  # Extract scalar value from the result



        # Apply pagination if limit is not -1
        if limit != -1:
            stmt = stmt.limit(limit).offset(offset)

        # Add the hierarchical data loading
        stmt = stmt.options(
            selectinload(User.role_links).selectinload(UserRoleLink.role),
            selectinload(User.role_links)
            .selectinload(UserRoleLink.role)
            .selectinload(Role.role_links)
            .selectinload(RolePermissionLink.permission)
            .selectinload(Permission.menu),
        )

        # Execute the query and fetch results
        result = await session.exec(stmt)
        users = result.all()

        return users, total_count

    async def get_user_with_hierarchy(self, session: AsyncSession, user_id: int):
        """
        Retrieve a single user with their roles, permissions, and menus.
        """
        query = (
            select(User)
            .where(User.id == user_id, User.disable == False)
            .options(
                # Load roles through UserRoleLink
                selectinload(User.role_links)
                .selectinload(UserRoleLink.role)
                # Load permissions through RolePermissionLink
                .selectinload(Role.role_links)
                .selectinload(RolePermissionLink.permission)
                # Load menus from Permission
                .selectinload(Permission.menu),
            )
        )
        result = await session.exec(query)
        return result.first()






    async def user_has_permission(self,session: AsyncSession, user_id: int, allowed_permissions: List[str]) -> bool:
        """
        Check if a user has any of the allowed permissions directly in the database.
        """
        query = (
            select(1)  # Select a dummy value (e.g., 1) if the user has matching permissions
            .select_from(User)
            .join(User.role_links)
            .join(UserRoleLink.role)
            .join(Role.role_links)
            .join(RolePermissionLink.permission)
            .where(
                User.id == user_id,
                User.disable == False,
                Permission.name.in_(allowed_permissions)  # Check for any matching permissions
            )
        )
        result = await session.scalar(query)
        return result is not None  # Return True if a row exists, otherwise False









    async def get_roles_difference(self, session: AsyncSession, user_id: int) -> Tuple[List[Role], List[Role]]:
        """
        Get the roles a user currently has and the roles they do not have.

        Args:
            session (AsyncSession): Database session.
            user_id (int): ID of the user to fetch roles for.

        Returns:
            Tuple[List[Role], List[Role]]: A tuple containing the roles the user currently has and the roles they do not have.
        """
        # Fetch all roles in the system
        all_roles_query = select(Role)
        all_roles_result = await session.exec(all_roles_query)
        all_roles = all_roles_result.all()

        # Fetch roles assigned to the user using get_existing_user_roles
        existing_roles = await self.get_existing_user_roles(session, user_id)

        # Compute roles the user does not have
        existing_role_ids = {role.id for role in existing_roles}
        not_assigned_roles = [role for role in all_roles if role.id not in existing_role_ids]

        return existing_roles, not_assigned_roles
    


    async def check_user_role(user: User, allowed_roles: List[str]) -> bool:
        """
        Check if any of user's roles match the allowed roles.
        Assumes `user.roles` is a list of Role objects with an attribute `name`.
        """
        user_roles = {role.name for role in user.roles}
        return any(role in user_roles for role in allowed_roles)

