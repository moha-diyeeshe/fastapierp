from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from sqlmodel import SQLModel

# Request schema for creating a user log
class UserLogBase(SQLModel):
    user_id: Optional[int]
    action: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[str] = None
    disable: Optional[bool] = False

class UserLogCreateModel(UserLogBase):
    pass 


# Response schema for returning user log details
class UserLogRead(UserLogBase):
    id: int
    user_id: int
    action: str
    timestamp: datetime
    ip_address: Optional[str] = None
    details: Optional[str] = None

class PaginatedUserLogsResponse(BaseModel):
    userlogs: List[UserLogBase]
    total: int
    limit: int
    offset: int
    query: Optional[str] = None