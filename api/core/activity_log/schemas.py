from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ActivityLogBase(BaseModel):
    user_id: Optional[int] = Field(None, description="User ID who performed the action")
    action: str = Field(..., description="Action performed, e.g., CREATE, UPDATE, DELETE")
    model_name: str = Field(..., description="The name of the model affected")
    record_id: int = Field(..., description="The ID of the affected record")
    data_before: Optional[Dict[str, Any]] = Field(None, description="State before the action")
    data_after: Optional[Dict[str, Any]] = Field(None, description="State after the action")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "action": "UPDATE",
                "model_name": "ToDo",
                "record_id": 100,
                "data_before": {"title": "Old Title"},
                "data_after": {"title": "New Title"}
            }
        }

class ActivityLogRead(ActivityLogBase):
    id: int = Field(..., description="Unique identifier for the activity log")
    timestamp: datetime = Field(..., description="Timestamp when the action occurred")
    disabled: bool = Field(..., description="Whether the log is disabled")

    class Config:
        json_schema_extra = {
            "example": {
                **ActivityLogBase.Config.json_schema_extra["example"],
                "id": 1,
                "timestamp": "2023-01-01T12:00:00",
                "disabled": False
            }
        }

class PaginatedActivityLogsResponse(BaseModel):
    logs: List[ActivityLogRead]
    total: int = Field(..., description="Total number of activity logs")
    limit: int = Field(..., description="Number of logs per page")
    offset: int = Field(..., description="Offset for pagination")

    class Config:
        json_schema_extra = {
            "example": {
                "logs": [ActivityLogRead.Config.json_schema_extra["example"]],
                "total": 50,
                "limit": 10,
                "offset": 0
            }
        }
