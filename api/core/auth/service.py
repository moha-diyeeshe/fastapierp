from typing import List, Optional
import logging
from api.core.roles.models import Role, UserRoleLink
from api.utility.errors import UserAlreadyExists, UserNotFound
from sqlmodel import select, or_
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.auth.models import User
from api.utility.totp import TOTPService
from .schemas import UserCreateModel, UserTotpModel
from api.utility.utils import generate_hashed_password
from fastapi import HTTPException,status

from api.core.roles.service import RoleService
from sqlalchemy.orm import selectinload



class UserService:
    async def get_user_by_phone(
            self,
            session: AsyncSession,
            username: Optional[str] = None,
            phone: Optional[str] = None,
            email: Optional[str] = None
    ):
        # Build the query conditionally based on the provided arguments
        filters = []
        if phone:
            filters.append(User.phone == phone)
        if username:
            filters.append(User.username == username)
        if email:
            filters.append(User.email == email)
        # Combine filters using `or_`
        statement = select(User).where(or_(*filters))
        # statement = select(User).where(User.phone == phone)

        result = await session.exec(statement)

        user = result.first()

        return user

    async def user_exists(
            self,
            session: AsyncSession,
            username: Optional[str] = None,
            phone: Optional[str] = None,
            email: Optional[str] = None
    ):
        user = await self.get_user_by_phone(session, username, phone, email)
        return True if user is not None else False


    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        user_data_dict = user_data.model_dump()

        new_user = User(**user_data_dict)

        new_user.password_hash = generate_hashed_password(user_data_dict["password"])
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
        result = await session.exec(select(User).filter(User.id == user_id))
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
        result = await session.exec(select(User).filter(User.id == user_id))
        user = result.first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.session_token = secret

        # Commit the transaction
        await session.commit()
        # Refresh the instance to reflect changes
        await session.refresh(user)
        return user

    async def get_all_users_with_roles(self, session: AsyncSession):
        # Use `selectinload` to eagerly load the `roles` relationship
        query = select(User).options(selectinload(User.roles))
        result = await session.execute(query)
        users = result.scalars().all()
        return users

    async def assign_roles_to_user(
        self, session: AsyncSession, user_id: int, role_ids: List[int]
    ):
        """
        Assign roles to a user.

        Args:
            session (AsyncSession): Database session.
            user_id (int): The ID of the user.
            role_ids (List[int]): List of role IDs to assign.

        Raises:
            HTTPException: If user or roles are not found.

        Returns:
            User: The updated user with roles assigned.
        """
        logging.info(f"Assigning roles {role_ids} to user {user_id}")

        # Fetch the user
        user = await session.get(User, user_id)
        if not user:
            logging.error(f"User with ID {user_id} not found.")
            raise UserAlreadyExists

        # Fetch and validate roles
        roles = []
        for role_id in role_ids:
            role = RoleService.get_role_by_id(Role, role_id)
            roles.append(role)

        # Clear existing roles (optional, depending on requirements)
        # await session.exec(select(UserRoleLink).where(UserRoleLink.user_id == user.id).delete())

        # Assign new roles
        for role in roles:
            link = UserRoleLink(user_id=user.id, role_id=role.id)
            session.add(link)

        await session.commit()
        await session.refresh(user)

        logging.info(f"Roles {role_ids} successfully assigned to user {user.username}")
        return user

