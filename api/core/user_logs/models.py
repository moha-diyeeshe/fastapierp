from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class UserLog(SQLModel, table=True):
    __tablename__ = 'userlogs'

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id",nullable=True)
    action: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None
    details: Optional[str] = None
    disable: bool = Field(default=False, index=True)  # Soft delete field
