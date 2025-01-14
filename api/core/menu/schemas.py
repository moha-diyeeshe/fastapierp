from pydantic import BaseModel
from typing import List, Optional

class MenuModel(BaseModel):
    id: int
    name: str
    url: Optional[str] = None  # URL associated with the menu, default to None
    icon: Optional[str] = None  # Icon representation of the menu, default to None
    sort_by: int
    parent_id: Optional[int] = None

    class Config:
        orm_mode = True  # Enable compatibility with ORM objects
        from_attributes = True









class MenuUpdate(BaseModel):
    id: int
    name: str
    url: Optional[str] = None
    icon: Optional[str] = None
    sort_by: int
    parent_id: Optional[int] = None

    class Config:
        orm_mode = True  



class MenuReadModel:
    id: int
    name: str
    url: Optional[str] = None  # URL associated with the menu, default to None
    icon: Optional[str] = None  # Icon representation of the menu, default to None



class MenuCreateModel(BaseModel):
    name: str
    url: Optional[str] = None
    icon: Optional[str] = None
    sort_by: int
    parent_id: Optional[int] = None