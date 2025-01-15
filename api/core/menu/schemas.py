import re
from pydantic import BaseModel, field_validator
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
    name: str
    url: Optional[str] = None
    icon: Optional[str] = None
    sort_by: int
    parent_id: Optional[int] = None

    class Config:
        orm_mode = True  



    @field_validator("name")
    def validate_name(cls, value: str) -> str:
        """
        Ensure the name is not null, not empty, not just whitespace, and contains only A-Z or a-z.
        """
        value = value.strip()  # Remove leading and trailing whitespace
        if not value:
            raise ValueError("Name must not be null, empty, or consist only of whitespace.")
        if not re.fullmatch(r"^[a-zA-Z]+$", value):
            raise ValueError("Name must contain only uppercase and lowercase letters (A-Z, a-z).")
        return value
    

    @field_validator("url")
    def validate_url(cls, value: str) -> str:
        """
        Ensure the URL starts with `/` and contains only uppercase and lowercase letters (A-Z, a-z).
        """
        if not re.fullmatch(r"^(/[a-zA-Z]+)+$", value):
            raise ValueError("URL must start with '/' and contain only uppercase and lowercase letters (A-Z, a-z).")
        return value
    
   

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
    
    @field_validator("name")
    def validate_name(cls, value: str) -> str:
        """
        Ensure the name contains only uppercase and lowercase letters (A-Z, a-z).
        """
        if not re.fullmatch(r"^[a-zA-Z]+$", value):
            raise ValueError("Name must contain only uppercase and lowercase letters (A-Z, a-z).")
        return value

    @field_validator("url")
    def validate_url(cls, value: str) -> str:
        """
        Ensure the URL starts with `/` and contains only uppercase and lowercase letters (A-Z, a-z).
        """
        if not re.fullmatch(r"^(/[a-zA-Z]+)+$", value):
            raise ValueError("URL must start with '/' and contain only uppercase and lowercase letters (A-Z, a-z).")
        return value


class PaginatedMenusResponse(BaseModel):
    menus: List[MenuModel]
    total: int
    limit: int
    offset: int
    query: Optional[str] = None
    