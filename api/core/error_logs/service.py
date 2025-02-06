import os
from typing import Optional
from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from datetime import datetime

from api.core.error_logs.schema import ErrorLogRead
from .models import ErrorLog  # Assuming ErrorLog is correctly defined in your models
import traceback




class ErrorLogService:
    async def create_error_log(self, session: AsyncSession, log_data: dict) -> None:
        exc = log_data['exc']  # Assuming that 'exc' is always provided
        full_traceback = ''.join(traceback.format_exception(type(exc), exc, exc.__traceback__))

        print(f" the format--------------------------------------------{full_traceback}")
        # Extract the last call from the traceback for specific file and line
        last_call = traceback.extract_tb(exc.__traceback__)[-1]

        # Create the error log object
        error_log = ErrorLog(
            error=str(exc),     # the important part of the error
            full_traceback=full_traceback,  # Storing the complete traceback
            path=log_data.get("path", ""),
            method=log_data.get("method", ""),
            status_code=log_data.get("status_code", 500),
            trace_id=log_data.get("trace_id", ""),
            file=last_call.filename,  # File where the error occurred
            line=last_call.lineno    # Line number where the error occurred
        )
        session.add(error_log)
        await session.commit()

    async def get_error_log_by_id(self, session: AsyncSession, log_id: int) -> ErrorLog:
        """Retrieve an ErrorLog by its ID."""
        result = await session.exec(select(ErrorLog).where(ErrorLog.id == log_id))
        error_log = result.first()
        if not error_log:
            raise HTTPException(status_code=404, detail="ErrorLog not found")
        return error_log

    async def get_all_error_logs(self, session: AsyncSession, skip: int = 0, limit: int = 10, search_query: Optional[str] = None) -> tuple[list[ErrorLogRead], int]:
        """Retrieve all ErrorLog entries with optional search and pagination."""
        query = select(ErrorLog)
        if search_query:
            query = query.where(ErrorLog.error.ilike(f"%{search_query}%"))

        total_query = await session.exec(select(func.count()).select_from(query.subquery()))
        total = total_query.one()

        query = query.offset(skip).limit(limit)
        result = await session.exec(query)
        logs = result.all()

        # Convert each ErrorLog SQLAlchemy model instance to a dictionary suitable for Pydantic validation
        logs_read = [ErrorLogRead(**log.model_dump()) for log in logs]  # Ensure that your ErrorLog model has a .dict() method or manually map the fields

        return logs_read, total


    # Typically, update and delete methods are not implemented for error logs as they should be immutable and retained for audit/history purposes.
