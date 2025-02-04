
from sqlmodel import SQLModel, Field
from sqlalchemy import JSON, Integer, DateTime, Column, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional, Any, Dict
import json


class ActivityLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    action: str = Field(...)
    model_name: str = Field(...)
    record_id: int = Field(...)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    data_before: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    data_after: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    # created_at = Field(default_factory=datetime.utcnow)
    disabled: Optional[bool] = Field(default=False)

    
