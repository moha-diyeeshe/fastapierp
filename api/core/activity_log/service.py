from sqlmodel import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime

from api.core.activity_log.models import ActivityLog

class ActivityLogService:
    async def create_activity_log(
        self,
        session: AsyncSession,
        user_id: Optional[int],
        action: str,
        model_name: str,
        record_id: int,
        data_before: Optional[Dict[str, Any]] = None,
        data_after: Optional[Dict[str, Any]] = None,
    ) -> ActivityLog:
        """Create a new activity log entry."""
        # Serialize data_before and data_after
        serialized_data_before = self.serialize_data(data_before) if data_before else None
        serialized_data_after = self.serialize_data(data_after) if data_after else None

        activity_log = ActivityLog(
            user_id=user_id,
            action=action,
            model_name=model_name,
            record_id=record_id,
            data_before=serialized_data_before,
            data_after=serialized_data_after,
        )
        session.add(activity_log)
        await session.commit()
        await session.refresh(activity_log)
        return activity_log

    def serialize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively convert datetime objects to strings in a dictionary."""
        serialized = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                serialized[key] = value.isoformat()  # Convert datetime to ISO format string
            elif isinstance(value, dict):
                serialized[key] = self.serialize_data(value)  # Recursively serialize nested dictionaries
            else:
                serialized[key] = value
        return serialized


    async def get_activity_logs(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        user_id: Optional[int] = None,
        action: Optional[str] = None,
        model_name: Optional[str] = None,
        record_id: Optional[int] = None,
    ) -> List[ActivityLog]:
        """Retrieve activity logs with optional filtering."""
        query = select(ActivityLog)

        # Apply filters
        if start_date:
            query = query.where(ActivityLog.timestamp >= start_date)
        if end_date:
            query = query.where(ActivityLog.timestamp <= end_date)
        if user_id:
            query = query.where(ActivityLog.user_id == user_id)
        if action:
            query = query.where(ActivityLog.action == action)
        if model_name:
            query = query.where(ActivityLog.model_name == model_name)
        if record_id:
            query = query.where(ActivityLog.record_id == record_id)

        # Apply pagination
        query = query.offset(skip).limit(limit)

        result = await session.execute(query)
        return result.scalars().all()

    async def get_activity_log_by_id(
        self,
        session: AsyncSession,
        log_id: int,
    ) -> Optional[ActivityLog]:
        """Retrieve a specific activity log by its ID."""
        result = await session.execute(select(ActivityLog).where(ActivityLog.id == log_id))
        return result.scalars().first()

    async def disable_activity_log(
        self,
        session: AsyncSession,
        log_id: int,
    ) -> bool:
        """Disable an activity log by marking it as disabled."""
        activity_log = await self.get_activity_log_by_id(session, log_id)
        if not activity_log:
            return False

        activity_log.disabled = True
        session.add(activity_log)
        await session.commit()
        return True