from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel

# Request schema for creating a user log
class UserLogBase(SQLModel):
    user_id: Optional[int]
    action: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[str] = None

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



# from pydantic import BaseModel
# from datetime import datetime

# class UserLogBase(BaseModel):
#     user_id: int
#     action: str
#     ip_address: str
#     details: str

# class UserLogCreate(UserLogBase):
#     pass

# class UserLog(UserLogBase):
#     id: int
#     timestamp: datetime

#     # class Config:
#     #     orm_mode = True