from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ErrorLogBase(BaseModel):
    error: str = Field(..., description="The detailed error message")
    full_traceback: Optional[str] = Field(..., description="The detailed error message")
    method: Optional[str] = Field(None, max_length=140, description="HTTP method causing the error")
    path: Optional[str] = Field(None, max_length=140, description="Request path where the error occurred")
    file: Optional[str] = Field(None, max_length=140, description="the file that the error occurred")
    status_code: Optional[int] = Field(None, description="HTTP status code returned")
    line: Optional[int] = Field(None, description="teh line number of that error ")
    trace_id: Optional[str] = Field(None, max_length=140, description="Trace ID for correlating logs")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Division by zero error",
                "method": "POST",
                "path": "/api/v1/resource",
                "status_code": 500,
                "trace_id": "xyz123"
            }
        }




class ErrorLogRead(ErrorLogBase):
    id: int = Field(..., description="Unique identifier for the error log")
    created_date: datetime = Field(..., description="Timestamp when the error was logged")
    modified_date: Optional[datetime] = Field(None, description="Timestamp when the error log was last updated")

    class Config:
        json_schema_extra = {
            "example": {
                **ErrorLogBase.Config.json_schema_extra['example'],
                "id": 1,
                "created_date": "2023-01-01T12:00:00",
                "modified_date": "2023-01-02T12:00:00"
            }
        }




class PaginatedErrorLogsResponse(BaseModel):
    logs: List[ErrorLogRead]
    total: int = Field(..., description="Total number of error logs")
    limit: int = Field(..., description="Number of error logs per page")
    offset: int = Field(..., description="Offset for pagination")

    class Config:
        json_schema_extra = {
            "example": {
                "logs": [ErrorLogRead.Config.json_schema_extra['example']],
                "total": 50,
                "limit": 10,
                "offset": 0
            }
        }
