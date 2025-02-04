from typing import Optional
from fastapi import APIRouter, FastAPI, Depends, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.error_logs.schema import ErrorLogRead, PaginatedErrorLogsResponse
from api.core.error_logs.service import ErrorLogService
from api.db.main import get_session

from sqlalchemy.exc import SQLAlchemyError

error_log_router = todo_router = APIRouter()
error_log_service = ErrorLogService()

@error_log_router.get("/error-logs/", response_model=PaginatedErrorLogsResponse)
async def read_error_logs(
    skip: int = Query(0, description="Number of records to skip for pagination"),
    limit: int = Query(10, description="Number of records to return"),
    search_query: Optional[str] = Query(None, description="Search term to filter error logs"),
    session: AsyncSession = Depends(get_session)
):
    logs, total = await error_log_service.get_all_error_logs(session, skip, limit, search_query)
    return PaginatedErrorLogsResponse(logs=logs, total=total, limit=limit, offset=skip)

@error_log_router.get("/error-logs/{log_id}", response_model=ErrorLogRead)
async def read_error_log_by_id(
    log_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Retrieve a single ErrorLog by its ID."""
    error_log = await error_log_service.get_error_log_by_id(session, log_id)
    return ErrorLogRead(**error_log.model_dump())  # Ensure conversion to Pydantic model


@error_log_router.get("/test/error")
async def test_error():
    raise Exception("This is a test exception for error logging.")

@error_log_router.get("/test/db-error")
async def test_db_error():
    # Assuming you have a function that could cause a database error
    raise SQLAlchemyError("This is a simulated SQLAlchemy error.")
