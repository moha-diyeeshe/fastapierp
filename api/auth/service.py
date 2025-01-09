from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from api.auth.models import User
from .schemas import UserCreateModel, UserTotpModel
from api.utility.utils import generate_passwd_hash
from fastapi import HTTPException


class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)

        result = await session.exec(statement)

        user = result.first()

        return user

    async def user_exists(self, email, session: AsyncSession):
        user = await self.get_user_by_email(email, session)

        return True if user is not None else False

    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        user_data_dict = user_data.model_dump()

        new_user = User(**user_data_dict)

        new_user.password_hash = generate_passwd_hash(user_data_dict["password"])
        new_user.role = "user"

        session.add(new_user)

        await session.commit()

        return new_user

    async def update_user(self, user: User, user_data: dict, session: AsyncSession):
        for k, v in user_data.items():
            setattr(user, k, v)

        await session.commit()

        return user


    async def update_user_session_token(self,user_id: int,secret:str,session: AsyncSession):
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
