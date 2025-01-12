from pydantic import BaseModel
from typing import Optional


class PermissionCreateModel(BaseModel):
    name: str
    description: Optional[str]
    menu_id: Optional[int]

    class Config:
        orm_mode = True
class PermissionUpdateModel(BaseModel):
    name: Optional[str]
    description: Optional[str]
    menu_id: Optional[int]

    class Config:
        orm_mode = True



class PermissionModel(BaseModel):
    id: int
    name: str
    description: Optional[str]
    menu_id: Optional[int]

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "title": "Permission Schema",
            "description": "Schema representing a permission in the system.",
            "examples": [
                {"id": 1, "name": "View Dashboard", "description": "Permission to view the dashboard", "menu_id": 1},
                {"id": 2, "name": "Edit Users", "description": "Permission to edit user details", "menu_id": 2},
            ],
        },
    }

