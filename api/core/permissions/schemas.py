from api.core.menu.schemas import MenuModel
from pydantic import BaseModel
from typing import List, Optional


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



# class PermissionModel(BaseModel):
#     id: int
#     name: str
#     description: Optional[str]
#     menu_id: Optional[int]

#     model_config = {
#         "from_attributes": True,
#         "json_schema_extra": {
#             "title": "Permission Schema",
#             "description": "Schema representing a permission in the system.",
#             "examples": [
#                 {"id": 1, "name": "View Dashboard", "description": "Permission to view the dashboard", "menu_id": 1},
#                 {"id": 2, "name": "Edit Users", "description": "Permission to edit user details", "menu_id": 2},
#             ],
#         },
#     }










class PermissionModel(BaseModel):
    id: int
    name: str
    description: Optional[str] = None  # Ensure this matches the DB field definition
    menu: Optional[MenuModel] = []  # Properly handle `menu` as nested data

    class Config:
        orm_mode = True
        from_attributes = True






class PermissionCreationResponseModel(BaseModel):
    message: str
    permission: PermissionModel  # Assuming PermissionModel already exists and handles nested serialization

    class Config:
        from_attributes = True  # Enables `.from_orm` for ORM models


class PaginatedPermissionsResponse(BaseModel):
    permissions: List[PermissionModel]
    total: int
    limit: int
    offset: int
    query: Optional[str]

    class Config:
        json_schema_extra = {
            "example": {
                "permissions": [
                    {"id": 1, "name": "View Reports"},
                    {"id": 2, "name": "Edit Data"}
                ],
                "total": 100,
                "limit": 10,
                "offset": 0,
                "query": "view"
            }
        }
