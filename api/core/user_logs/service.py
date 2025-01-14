from typing import List, Optional
from sqlmodel import  select
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.user_logs.models import UserLog
from api.core.user_logs.schemas import UserLogCreateModel

# Create a new user log
class UserLogsService:
    
    async def create_user_log(self,user_log_data: UserLogCreateModel,session: AsyncSession):
        user_log = user_log_data.model_dump()
        new_user_logs = UserLog(**user_log)
        session.add(new_user_logs)
        await session.commit()
        return new_user_logs

    # Retrieve all user logs
    async def get_all_user_logs(self,session:AsyncSession , query: Optional[str] = None) -> List[UserLog]:
         statement = select(UserLog)
         if query:
            statement = statement.where(UserLog.name.ilike(f"%{query}%"))
         result = await session.execute(statement)
         return result.scalars().all()
    
        # result = await session.exec(select(UserLog))
        # return result.all()
        # statement = select(UserLog)
        # return session.exec(statement).all()
        
        
    # async def get_all_menus(self, session: AsyncSession, query: Optional[str] = None) -> List[Menu]:
    #     statement = select(Menu)
    #     if query:
    #         statement = statement.where(Menu.name.ilike(f"%{query}%"))
    #     result = await session.execute(statement)
    #     return result.scalars().all()
    # Retrieve a single user log by ID
    async def get_user_log_by_id(self, id: int,session: AsyncSession) -> UserLog | None:
        return await session.get(UserLog, id)

    # Update a user log
    async def update_user_log(self,session: AsyncSession, log_id: int, log_data: UserLogCreateModel) -> UserLog | None:
        query = select(UserLog).where(UserLog.id == log_id)
        result = await session.exec(query)
        menu = result.first()
        if not menu:
            return None
        # Update the fields provided in the request
        for key, value in log_data.dict(exclude_unset=True).items():
            setattr(menu, key, value)
        # Commit the changes
        session.add(menu)
        await session.commit()
        await session.refresh(menu)  # Refresh to get updated data from the database
        return menu
    
        # user_log = session.get(UserLog, log_id)
        # if user_log:
        #     for key, value in log_data.model_dump(exclude_unset=True).items():
        #         setattr(user_log, key, value)
        #     session.commit()
        #     session.refresh(user_log)
        # return user_log

    # Delete a user log
    async def delete_user_log(self,log_id: int,session: AsyncSession) -> bool:
         query = select(UserLog).where(UserLog.id == log_id)
         result = await session.exec(query)
         menu = result.first()
         if not menu:
            return False
        # Delete the menu
         await session.delete(menu)
         await session.commit()
         return True
        # user_log = session.get(UserLog, log_id)
        # if user_log:
        #     session.delete(user_log)
        #     session.commit()
        #     return True
        # return False
