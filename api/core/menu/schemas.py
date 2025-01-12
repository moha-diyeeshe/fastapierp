from datetime import datetime
from sqlmodel import SQLModel, Field
from typing import Optional

class MenuBase(SQLModel):
    name: str = Field(max_length=100)
    icon: Optional[str] = Field(default=None, max_length=50)
    url: str = Field(max_length=255)
    sort_by: int
    parent_id: Optional[int]
    
class MenuCreateModel(MenuBase):
    pass 
class MenuUpdate(SQLModel):
    name: str 
class MenuReadModel(MenuBase):
    id: int
    parent_id: Optional[int] = Field(default=None)
    created_at: datetime
    updated_at: datetime
