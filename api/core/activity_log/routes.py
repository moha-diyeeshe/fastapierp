from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from .schemas import PaginatedActivityLogsResponse, ActivityLogRead
from .service import ActivityLogService
from api.db.main import get_session

activity_log_router = APIRouter()
activity_log_service = ActivityLogService()

@activity_log_router.get("/activity-logs/", response_model=PaginatedActivityLogsResponse)
async def read_activity_logs(
    skip: int = Query(0, description="Number of records to skip for pagination"),
    limit: int = Query(10, description="Number of records to return"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    action: Optional[str] = Query(None, description="Filter by action type"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    model_name: Optional[str] = Query(None, description="Filter by model name"),
    record_id: Optional[int] = Query(None, description="Filter by record ID"),
    session: AsyncSession = Depends(get_session),
):
    logs = await activity_log_service.get_activity_logs(
        session, skip, limit, user_id=user_id, action=action, model_name=model_name, record_id=record_id,start_date=start_date, end_date=end_date
    )
    total = len(logs)  # Simple total count, optimize if needed

    #  Convert SQLModel ORM objects to Pydantic models
    logs_pydantic = [ActivityLogRead(**log.model_dump()) for log in logs]


    return PaginatedActivityLogsResponse(logs=logs_pydantic, total=total, limit=limit, offset=skip)


@activity_log_router.get("/activity-logs/{log_id}", response_model=ActivityLogRead)
async def get_activity_log(
    log_id: int ,
    session: AsyncSession = Depends(get_session),
):
    log = await activity_log_service.get_activity_log_by_id(session, log_id)
    if not log:
        raise HTTPException(status_code=404, detail="Activity Log not found")
    return ActivityLogRead(**log.model_dump())  # Ensure correct Pydantic conversion



