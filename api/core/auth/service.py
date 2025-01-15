from typing import List, Optional
import logging

from api.core.permissions.models import Permission, RolePermissionLink
from api.core.roles.models import Role, UserRoleLink
from api.utility.errors import UserAlreadyExists, UserNotFound
from sqlmodel import select, or_,and_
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
        
        print(f"----Received Data: username={username}, phone={phone}, email={email}----")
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
        print(statement)

        result = await session.exec(statement)

        user = result.first()
        print(user)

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
        result = await session.exec(select(User).filter(User.id == user_id,User.disable==False))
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
        result = await session.exec(select(User).filter(User.id == user_id,User.disable==False))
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
            self, session: AsyncSession, user_id: int, role_id: int
    ):
        """
Fetch all existing permissions for a given role.

Args:
session (AsyncSession): Database session.
role_id (int): ID of the role to fetch permissions for.

Returns:
List[Permission]: A list of existing permissions for the role.
        """
        existing_roles = await session.exec(
            select(UserRoleLink).where(UserRoleLink.user_id == user_id)
        )
        existing_links = existing_roles.all()

        existing_roles = []
        for link in existing_roles:
            roles = await session.get(Role, link.role_id)
            if roles:
                existing_roles.append(roles)
        return existing_roles

    async def delete_user_roles(self, session: AsyncSession, user_id: int) -> None:
        """
        Delete all roles assigned to a user.
        """
        await session.exec(
            delete(UserRoleLink).where(UserRoleLink.user_id == user_id)
        )

    async def assign_roles(self, session: AsyncSession, user_id: int, role_ids: List[int]) -> None:
        """
        Assign new roles to a user.
        """
        for role_id in role_ids:
            session.add(UserRoleLink(user_id=user_id, role_id=role_id))
        await session.commit()

    async def get_all_users_with_hierarchy(self, session: AsyncSession) -> List[User]:
        """
        Fetch all users with their roles, permissions, and menus.
        """
        stmt = (
            select(User)
            .options(
                # Load UserRoleLink → Role
                selectinload(User.role_links).selectinload(UserRoleLink.role),
                # Load Role → RolePermissionLink → Permission → Menu
                selectinload(User.role_links)
                .selectinload(UserRoleLink.role)
                .selectinload(Role.role_links)
                .selectinload(RolePermissionLink.permission)
                .selectinload(Permission.menu),
            )
        )
        result = await session.exec(stmt)
        return result.all()

    async def get_user_with_hierarchy(self, session: AsyncSession, user_id: int):
        """
        Retrieve a single user with their roles, permissions, and menus.
        """
        query = (
            select(User)
            .where(User.id == user_id)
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
