from api.core.menu.schemas import MenuModel
from pydantic import BaseModel, ConfigDict
from typing import List, Optional


class PermissionCreateModel(BaseModel):
    name: str
    description: Optional[str]
    menu_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)


class PermissionUpdateModel(BaseModel):
    name: Optional[str]
    description: Optional[str]
    menu_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)


class PermissionModel(BaseModel):
    id: int
    name: str
    description: Optional[str] = None  # Ensure this matches the DB field definition
    menu: Optional[MenuModel] = []  # Properly handle `menu` as nested data

    model_config = ConfigDict(from_attributes=True)


class PermissionCreationResponseModel(BaseModel):
    message: str
    permission: PermissionModel  # Assuming PermissionModel already exists and handles nested serialization

    model_config = ConfigDict(from_attributes=True)


class PaginatedPermissionsResponse(BaseModel):
    permissions: List[PermissionModel]
    total: int
    limit: int
    offset: int
    query: Optional[str]

    model_config = ConfigDict(
        json_schema_extra={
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
    )
