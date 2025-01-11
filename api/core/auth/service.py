from typing import Optional
import logging
from sqlmodel import select, or_
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.auth.models import User
from api.utility.totp import TOTPService
from .schemas import UserCreateModel, UserTotpModel
from api.utility.utils import generate_hashed_password
from fastapi import HTTPException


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
            logging.info(f"phone: ${phone}")
        if username:
            filters.append(User.username == username)
            logging.info(f"username: ${username}")
        if email:
            filters.append(User.email == email)
            logging.info(f"email: ${email}")
        logging.info(f"filters: ${or_(*filters)}")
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

        logging.info(user)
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
