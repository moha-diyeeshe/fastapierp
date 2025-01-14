from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.user_logs.models import UserLog
from api.core.user_logs.schemas import PaginatedUserLogsResponse, UserLogCreateModel,UserLogRead
from api.core.user_logs.service import UserLogsService
from api.db.main import get_session

user_logs_router = APIRouter()
user_logs_service=UserLogsService()


# Create a new user log
@user_logs_router.post("/logs",status_code=status.HTTP_201_CREATED)
async def create_log(user_log_data: UserLogCreateModel, session: AsyncSession = Depends(get_session)):
    new_user_logs= await user_logs_service.create_user_log(user_log_data,session)
    return{
         "message": "UserLogs Created Successfully !",
         "user_id": new_user_logs.user_id,
         "action":new_user_logs.action,
         "ip_address": new_user_logs.ip_address,
         "details": new_user_logs.details
    }
# Get all user logs
@user_logs_router.get("/logs", response_model=PaginatedUserLogsResponse)
async def read_logs(
     query: Optional[str] = Query(None),
    limit: int = Query(10, description="Limit the number of UserLogs returned"),
    offset: int = Query(0, description="Offset for pagination"),
    session: AsyncSession = Depends(get_session)):
    userlogs = await user_logs_service.get_all_user_logs(session, query=query)
    total = len(userlogs)
    paginated_userlogs = userlogs[offset: offset + limit] if limit != -1 else userlogs
    return {
        "userlogs": paginated_userlogs,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }
    # return user_logs_service.get_all_user_logs(session)
    #  users = await user_logs_service.get_all_user_logs(session)
    #  return users

 # Get a user log by ID
@user_logs_router.get("/logs/{id}", response_model=UserLog)
async def get_log(id: int, session: AsyncSession = Depends(get_session)):
    # logs = user_logs_service.get_user_log_by_id(id=id,session=session)
    logs=await user_logs_service.get_user_log_by_id(id=id,session=session)
    if not logs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"UserLog with ID {id} not found"
        )
    return logs

# # Update a user log
# @user_logs_router.put("/logs/{log_id}", response_model=UserLog)
# async def update_log(log_id: int, log_data: UserLogCreateModel, session: AsyncSession = Depends(get_session)):
#     updated_menu = await user_logs_service.update_user_log(
#         log_id=log_id, 
#         log_data=log_data, 
#         session=session
#     )
#     if not updated_menu:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Log with ID {log_id} not found"
#         )
#     return updated_menu

# # # Delete a user log
# @user_logs_router.delete("/logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_log(log_id: int, session: AsyncSession = Depends(get_session)):
#     menu_deleted = await user_logs_service.delete_user_log(log_id=log_id, session=session)
#     if not menu_deleted:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"UserLog with ID {log_id} not found"
#         )
